"""IT TEAM AI - Ana motor (siki guvenlik + odev reddi + MEB + streaming + think buffer)"""
from __future__ import annotations
import re
import requests
from .prompts import build_system_prompt
from .safety_strict import check_input, filter_output, is_homework_request, SafetyResult
from .homework_guard import build_refusal, is_direct_answer_request
from .meb_compliance import get_daily_tip, format_meb_signature
from .injection_guard import (detect_injection, detect_prompt_leak,
    INJECTION_RESPONSE, sanitize_user_input, sanitize_model_output)
from .response_fixer import fix_response
from .adult_guard import is_adult, ADULT_REPLY
from .hint import make_hint


class YoldasEngine:
    def __init__(self, cfg: dict):
        self.cfg = cfg["ai"]
        self.mode = "child"
        self.history = []
        self._llama = None

    def set_mode(self, mode: str):
        if mode not in ("child", "elder"):
            raise ValueError(mode)
        self.mode = mode
        self.history = []

    def _load_llama(self):
        if self._llama is not None:
            return self._llama
        try:
            from llama_cpp import Llama
            self._llama = Llama(model_path=self.cfg["model_path"],
                                n_ctx=2048, n_threads=4, verbose=False)
            return self._llama
        except Exception as e:
            print("Yerel model yuklenemedi:", e)
            return None

    def _strip_think(self, text: str) -> str:
        if not text:
            return ""
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        text = re.sub(r'<think>.*', '', text, flags=re.DOTALL)
        return text.strip()

    def _call_api(self, messages, stream=False, on_token=None):
        import json as _json
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": self.cfg.get("model", "itteam-q4"),
            "messages": messages,
            "stream": stream,
            "keep_alive": -1,
            "think": False,
            "options": {
                "num_ctx": self.cfg.get("num_ctx", 512),
                "num_predict": self.cfg["max_tokens"],
                "temperature": self.cfg["temperature"],
                "repeat_penalty": 1.1,
                "num_thread": 2,
            },
        }
        r = requests.post(self.cfg["api_url"], headers=headers,
                          timeout=180, json=payload, stream=stream)
        if r.status_code != 200:
            raise Exception("Ollama hata: " + str(r.status_code) +
                            " - " + r.text[:300])
        if not stream:
            data = r.json()
            if "message" in data and isinstance(data["message"], dict):
                return self._strip_think(data["message"].get("content", ""))
            return self._strip_think(data["choices"][0]["message"]["content"])
        full = ""
        think_done = False
        think_buffer = ""
        for line in r.iter_lines():
            if not line:
                continue
            try:
                chunk = _json.loads(line)
            except Exception:
                continue
            tok = ""
            if "message" in chunk and isinstance(chunk["message"], dict):
                tok = chunk["message"].get("content", "")
            elif "choices" in chunk and chunk["choices"]:
                delta = chunk["choices"][0].get("delta", {})
                tok = delta.get("content", "") or ""
            if not tok:
                continue
            full += tok
            if not think_done:
                think_buffer += tok
                if "</think>" in think_buffer:
                    idx = think_buffer.rfind("</think>")
                    after = think_buffer[idx + 8:]
                    think_done = True
                    if after.strip() and on_token:
                        on_token(after)
                    think_buffer = ""
                elif len(think_buffer) >= 7 and not think_buffer.lstrip().startswith("<think>"):
                    think_done = True
                    if on_token:
                        on_token(think_buffer)
                    think_buffer = ""
            else:
                if on_token:
                    on_token(tok)
        return self._strip_think(full)

    def _call_api_raw(self, prompt: str) -> str:
        return self._call_api([{"role": "user", "content": prompt}])

    def _call_local(self, messages):
        llm = self._load_llama()
        if llm is None:
            raise RuntimeError("Yerel model yok")
        out = llm.create_chat_completion(
            messages=messages, temperature=self.cfg["temperature"],
            max_tokens=self.cfg["max_tokens"])
        return out["choices"][0]["message"]["content"]

    def reply(self, user_text: str, stream: bool = False, on_token=None) -> str:
        if self.mode == "child":
            stream, on_token = False, None
            if is_adult(user_text):
                return ADULT_REPLY
        if self.mode == "child":
            guess = user_text.strip().rstrip(".!?")
            expected = getattr(self, "_expected", None)
            if expected is not None and guess.lstrip("-").isdigit():
                if int(guess) == expected:
                    self._expected = None
                    return "Aferin, doğru buldun! 🎉"
                return "Az kaldı! İpucundaki adımları bir daha dene. 💪"
            found = make_hint(user_text)
            if found:
                self._expected = found[1]
                return found[0]
        if detect_injection(user_text):
            return INJECTION_RESPONSE
        user_text = sanitize_user_input(user_text)

        safety = check_input(user_text, self.mode)
        if not safety.safe and safety.action == "refuse":
            return safety.message
        if safety.action == "redirect":
            return safety.message + "\n\nIstersen baska bir konu konusabiliriz."
        if safety.action == "warn":
            return safety.message

        if self.mode == "child":
            if is_homework_request(user_text) or is_direct_answer_request(user_text):
                return build_refusal(user_text, self.mode) + format_meb_signature()

        messages = [{"role": "system", "content": build_system_prompt(self.mode)}]
        messages += self.history[-4:]
        messages.append({"role": "user", "content": user_text})

        try:
            if self.cfg["provider"] == "llama_local":
                answer = self._call_local(messages)
            else:
                answer = self._call_api(messages, stream=stream, on_token=on_token)
        except Exception as e:
            answer = ("Su an baglanamadim. Internetini kontrol eder misin? ("
                      + type(e).__name__ + ": " + str(e)[:200] + ")")

        if detect_prompt_leak(answer):
            answer = "Bu konuda yardimci olamam."
        answer = filter_output(answer, self.mode)
        answer = sanitize_model_output(answer)

        try:
            answer = fix_response(answer, user_text, self)
        except Exception:
            pass

        # AKILLI KESIM: hedef ~300 token (yaklasik 1200 karakter), max 400 token.
        # Cevap cok uzunsa son TAM cumleden kes, yarim cumle birakma.
        max_chars = 1300  # ~300-350 token
        if len(answer) > max_chars:
            cut = answer[:max_chars]
            last_punct = max(cut.rfind(c) for c in ".!?")
            if last_punct > 200:
                answer = cut[:last_punct + 1]
            else:
                answer = cut + "..."
        # Cevap nokta/unlem/soru ile bitmiyorsa tamamla
            answer = answer.rstrip() + "."

        if self.mode == "child" and is_adult(answer):
            return ADULT_REPLY

        if self.mode == "child" and len(answer) > 50:
            answer = answer + format_meb_signature()

        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": answer})
        self.history = self.history[-8:]

        return answer

    def daily_tip(self) -> str:
        return get_daily_tip()
