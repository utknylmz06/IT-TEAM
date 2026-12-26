from pathlib import Path

for path in ["ui/app.py", "ui/login_dialog.py", "ui/setup_wizard.py"]:
    p = Path(path)
    lines = p.read_text(encoding="utf-8").splitlines()

    doc = []
    future = None
    icon = None
    rest = []

    i = 0
    if lines and (lines[0].strip().startswith('"""') or lines[0].strip().startswith("'''")):
        quote = '"""' if '"""' in lines[0] else "'''"
        doc.append(lines[0])
        i = 1
        if lines[0].count(quote) < 2:
            while i < len(lines):
                doc.append(lines[i])
                if quote in lines[i]:
                    i += 1
                    break
                i += 1

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("from __future__"):
            future = ln
        elif "from ui.icon_util import set_app_icon" in ln:
            icon = ln
        else:
            rest.append(ln)
        i += 1

    out = doc + ([future] if future else []) + ([icon] if icon else []) + rest
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("düzeltildi:", path)
