"""IT TEAM AI - Sohbet gecmisi (rol bazli)"""
from __future__ import annotations
import json, uuid
from datetime import datetime
from pathlib import Path

class ConversationStore:
    def __init__(self, data_dir="data", owner="child"):
        self.dir = Path(data_dir)
        self.dir.mkdir(exist_ok=True)
        self.file = self.dir / "conversations.json"
        self.owner = owner
        self.load()

    def load(self):
        if self.file.exists():
            self.data = json.loads(self.file.read_text(encoding="utf-8"))
        else:
            self.data = {"conversations": [], "active_id": None}
        if not self.list_for(self.owner):
            self.create("Ilk sohbet")

    def save(self):
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2),
                             encoding="utf-8")

    def set_owner(self, owner):
        self.owner = owner
        if not self.list_for(owner):
            self.create("Ilk sohbet")

    def create(self, title=None):
        cid = "c_" + uuid.uuid4().hex[:8]
        if not title:
            n = len(self.list_for(self.owner)) + 1
            title = "Sohbet " + str(n)
        c = {
            "id": cid,
            "title": title,
            "owner": self.owner,
            "created": datetime.now().isoformat(timespec="seconds"),
            "messages": []
        }
        self.data["conversations"].append(c)
        self.data["active_id_" + self.owner] = cid
        self.save()
        return c

    def delete(self, cid):
        self.data["conversations"] = [c for c in self.data["conversations"] if c["id"] != cid]
        if not self.list_for(self.owner):
            self.create("Ilk sohbet")
        self.save()

    def rename(self, cid, title):
        for c in self.data["conversations"]:
            if c["id"] == cid:
                c["title"] = title
                self.save()
                return True
        return False

    def get(self, cid):
        for c in self.data["conversations"]:
            if c["id"] == cid:
                return c
        return None

    def list_for(self, owner):
        return sorted(
            [c for c in self.data["conversations"] if c.get("owner", "child") == owner],
            key=lambda c: c["created"], reverse=True
        )

    def list_all(self):
        return sorted(self.data["conversations"],
                      key=lambda c: c["created"], reverse=True)

    def active(self):
        cid = self.data.get("active_id_" + self.owner)
        if cid:
            c = self.get(cid)
            if c and c.get("owner", "child") == self.owner:
                return c
        mine = self.list_for(self.owner)
        if mine:
            self.data["active_id_" + self.owner] = mine[0]["id"]
            self.save()
            return mine[0]
        return self.create("Ilk sohbet")

    def set_active(self, cid):
        c = self.get(cid)
        if c and c.get("owner", "child") == self.owner:
            self.data["active_id_" + self.owner] = cid
            self.save()

    def add_message(self, cid, role, content):
        c = self.get(cid)
        if not c:
            return
        c["messages"].append({
            "role": role,
            "content": content,
            "time": datetime.now().isoformat(timespec="seconds")
        })
        if (c["title"].startswith("Sohbet ") or c["title"] == "Ilk sohbet") and len(c["messages"]) == 1 and role == "user":
            c["title"] = content[:28] + ("..." if len(content) > 28 else "")
        self.save()
