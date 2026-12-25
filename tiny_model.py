#!/usr/bin/env python3
"""Sıfırdan minik Türkçe model — karakter seviyesi (5 GB RAM için optimize)"""

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

class TinyGPT(nn.Module):
    def __init__(self, vocab_size, d_model=96, n_head=4, n_layer=3, max_len=128):
        super().__init__()
        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.pos_emb = nn.Embedding(max_len, d_model)
        self.blocks = nn.ModuleList([
            nn.TransformerEncoderLayer(
                d_model=d_model, nhead=n_head,
                dim_feedforward=256, batch_first=True
            ) for _ in range(n_layer)
        ])
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab_size)
        self.max_len = max_len

    def forward(self, x):
        B, T = x.shape
        pos = torch.arange(T, device=x.device).unsqueeze(0)
        x = self.tok_emb(x) + self.pos_emb(pos)
        for blk in self.blocks:
            x = blk(x)
        x = self.norm(x)
        return self.head(x)

class CharDataset(Dataset):
    def __init__(self, text, seq_len=64):
        self.seq_len = seq_len
        self.chars = sorted(set(text))
        self.vocab = {c: i for i, c in enumerate(self.chars)}
        self.itos = {i: c for c, i in self.vocab.items()}
        self.data = torch.tensor([self.vocab[c] for c in text], dtype=torch.long)

    def __len__(self):
        return len(self.data) - self.seq_len

    def __getitem__(self, i):
        x = self.data[i:i+self.seq_len]
        y = self.data[i+1:i+self.seq_len+1]
        return x, y

def train():
    print("📖 Corpus okunuyor...")
    text = open("dataset/train_corpus.txt", "r", encoding="utf-8").read()
    print(f"📖 Corpus: {len(text)} karakter")

    ds = CharDataset(text)
    loader = DataLoader(ds, batch_size=16, shuffle=True)
    vocab_size = len(ds.chars)
    print(f"🔤 Sözlük: {vocab_size} karakter")

    model = TinyGPT(vocab_size)
    print(f"🧠 Parametre sayısı: {sum(p.numel() for p in model.parameters()):,}")

    opt = torch.optim.AdamW(model.parameters(), lr=3e-4)
    loss_fn = nn.CrossEntropyLoss()

    print("🚀 Eğitim başlıyor... (CPU, sabırlı ol)")
    for epoch in range(3):
        total = 0
        for i, (x, y) in enumerate(loader):
            logits = model(x)
            loss = loss_fn(logits.reshape(-1, vocab_size), y.reshape(-1))
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item()
            if i % 50 == 0:
                print(f"  Epoch {epoch+1} batch {i}: loss={loss.item():.3f}")
        print(f"Epoch {epoch+1}: ortalama loss={total/len(loader):.3f}")

    torch.save({
        "model": model.state_dict(),
        "chars": ds.chars,
        "itos": ds.itos,
    }, "models/tiny-yoldas.pt")
    print("✅ Kaydedildi: models/tiny-yoldas.pt")

    # Örnek üretim
    model.eval()
    prompt = "Merhaba"
    with torch.no_grad():
        ids = torch.tensor([[ds.vocab.get(c, 0) for c in prompt]])
        out = []
        for _ in range(50):
            logits = model(ids)
            nxt = logits[0, -1].argmax().item()
            out.append(ds.itos[nxt])
            ids = torch.cat([ids, torch.tensor([[nxt]])], dim=1)
            if ids.shape[1] >= model.max_len:
                break
    print("🎯 Deneme:", prompt + "".join(out))

if __name__ == "__main__":
    train()
