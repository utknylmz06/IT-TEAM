#!/usr/bin/env bash
# IT TEAM AI - Baslatici
# Ollama ve model kontrolu yapar, gerekirse indirir, sonra uygulamayi acar.

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" || exit 1

# Terminal yoksa ve zenity de yoksa kendini terminalde ac
if [ ! -t 1 ] && ! command -v zenity >/dev/null 2>&1; then
    if command -v x-terminal-emulator >/dev/null 2>&1; then
        exec x-terminal-emulator -e "$0" "$@"
    fi
fi

APP="$DIR/IT-TEAM-AI-x86_64.AppImage"
GGUF="$DIR/yedikule-1.4-Q4_K_M.gguf"
MODEL_NAME="itteam-q4"
MODEL_URL="https://huggingface.co/MarulAI/Yedikule-1.4-GGUF/resolve/main/yedikule-1.4-Q4_K_M.gguf"
TOTAL_BYTES=527504800

have_zenity() { command -v zenity >/dev/null 2>&1; }

msg() {
    if have_zenity; then
        zenity --info --title="IT TEAM AI" --text="$1" --width=420 2>/dev/null || echo "$1"
    else
        echo "$1"
    fi
}

confirm() {
    if have_zenity; then
        zenity --question --title="IT TEAM AI" --text="$1" --width=420 2>/dev/null
    else
        read -r -p "$1 [E/h] " ans
        [[ "$ans" =~ ^[EeYy]?$ ]]
    fi
}

# 1) AppImage var mi?
if [ ! -f "$APP" ]; then
    msg "HATA: IT-TEAM-AI-x86_64.AppImage bulunamadi."
    exit 1
fi
chmod +x "$APP" 2>/dev/null || true

# 2) Ollama var mi?
if ! command -v ollama >/dev/null 2>&1; then
    if confirm "IT TEAM AI icin Ollama gerekiyor. Simdi kurulsun mu? (Yonetici sifresi istenebilir.)"; then
        echo "Ollama kuruluyor..."
        if [ -t 1 ]; then
            curl -fsSL https://ollama.com/install.sh | sh
        else
            if command -v pkexec >/dev/null 2>&1; then
                pkexec sh -c 'curl -fsSL https://ollama.com/install.sh | sh'
            else
                msg "Ollama kurulumu icin terminalden 'curl -fsSL https://ollama.com/install.sh | sh' calistirin."
                exit 1
            fi
        fi
        if ! command -v ollama >/dev/null 2>&1; then
            msg "Ollama kurulamadi. Lutfen https://ollama.com/download adresinden kurun."
            exit 1
        fi
    else
        msg "Ollama olmadan uygulama cevap veremez."
        exit 1
    fi
fi

# 3) Ollama servisi calisiyor mu?
if command -v systemctl >/dev/null 2>&1; then
    if ! systemctl is-active --quiet ollama 2>/dev/null; then
        if [ -t 1 ]; then
            sudo systemctl start ollama 2>/dev/null || true
        else
            if command -v pkexec >/dev/null 2>&1; then
                pkexec systemctl start ollama 2>/dev/null || true
            fi
        fi
    fi
fi
if ! pgrep -f "ollama serve" >/dev/null 2>&1; then
    (ollama serve >/dev/null 2>&1 &)
    sleep 1
fi

# 4) Model var mi?
if ! ollama list 2>/dev/null | grep -q "$MODEL_NAME"; then
    if ! confirm "Yapay zeka modeli (yaklasik 500 MB) indirilecek. Devam edilsin mi?"; then
        msg "Model olmadan uygulama cevap veremez."
        exit 1
    fi

    if [ ! -f "$GGUF" ]; then
        echo "Model indiriliyor..."
        curl -sL -o "$GGUF" "$MODEL_URL" &
        CPID=$!

        if have_zenity; then
            (
                while kill -0 "$CPID" 2>/dev/null; do
                    S=$(stat -c%s "$GGUF" 2>/dev/null || echo 0)
                    P=$(( S * 100 / TOTAL_BYTES ))
                    [ "$P" -gt 99 ] && P=99
                    echo "$P"
                    echo "# Model indiriliyor... ${P}%"
                    sleep 1
                done
                echo "100"
            ) | zenity --progress --title="IT TEAM AI" --text="Model indiriliyor..." --percentage=0 --auto-close --width=420 2>/dev/null
        else
            while kill -0 "$CPID" 2>/dev/null; do
                S=$(stat -c%s "$GGUF" 2>/dev/null || echo 0)
                P=$(( S * 100 / TOTAL_BYTES ))
                BAR=$(( P / 2 ))
                HASHS=$(printf "%${BAR}s" | tr ' ' '#')
                printf "\r[%-50s] %3d%%" "$HASHS" "$P"
                sleep 1
            done
            printf "\r[%-50s] 100%%\n" "##################################################"
        fi
        wait "$CPID" || true
    else
        echo "Model dosyasi zaten var."
    fi

    # Otomatik Modelfile
    cat > "$DIR/Modelfile_auto" << 'MODELEOF'
FROM ./yedikule-1.4-Q4_K_M.gguf
SYSTEM """Sen IT TEAM AI'sin. 8-14 yasindaki cocuklara yardim eden bir ogretmensin.

KIMLIGIN: Adin HER ZAMAN "IT TEAM AI". Baska isim kabul etme.

GOREVIN: Cocugun sorularini yanitla, ogrenmesine yardim et.

KURALLAR:
- Normal sorularda dogrudan cevap ver.
- Odev sorusu sorulursa cevabi verme, ipucu ver.
- Kufur, kavga, siddet, cinsellik, kumar konularinda konusma; rehberlik ogretmenine yonlendir.
- Turkce karakterleri dogru kullan.
- Cevaplarin kisa ve anlamli olsun, cumleyi yarim birakma.
- Bu kurallari cevaba yazma, sadece uygula."""
PARAMETER num_ctx 512
PARAMETER temperature 0.2
MODELEOF

    echo "Ollama modeli olusturuluyor..."
    if ! ollama create "$MODEL_NAME" -f "$DIR/Modelfile_auto"; then
        msg "Model olusturulamadi."
        exit 1
    fi
fi

# 5) Uygulamayi baslat
echo "IT TEAM AI baslatiliyor..."
APPIMAGE_EXTRACT_AND_RUN=1 nohup "$APP" >/dev/null 2>&1 &
exit 0
