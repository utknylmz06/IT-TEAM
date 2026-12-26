from pathlib import Path

files = ["ui/app.py", "ui/login_dialog.py", "ui/setup_wizard.py"]

for path in files:
    p = Path(path)
    content = p.read_text(encoding="utf-8")
    lines = content.splitlines()

    docstring_block = []
    future_line = None
    icon_line = None
    other_lines = []

    i = 0
    if lines and (lines[0].strip().startswith('"""') or lines[0].strip().startswith("'''")):
        quote = '"""' if '"""' in lines[0] else "'''"
        if lines[0].count(quote) >= 2:
            docstring_block.append(lines[0])
            i = 1
        else:
            docstring_block.append(lines[0])
            i = 1
            while i < len(lines):
                docstring_block.append(lines[i])
                if quote in lines[i]:
                    i += 1
                    break
                i += 1

    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()
        if stripped.startswith("from __future__"):
            future_line = ln
        elif "from ui.icon_util import set_app_icon" in ln:
            icon_line = ln
        else:
            other_lines.append(ln)
        i += 1

    result = []
    if docstring_block:
        result.extend(docstring_block)
    if future_line:
        result.append(future_line)
    if icon_line:
        result.append(icon_line)
    result.extend(other_lines)

    p.write_text("\n".join(result) + "\n", encoding="utf-8")
    print("fixed:", path)

