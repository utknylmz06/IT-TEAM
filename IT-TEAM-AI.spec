# -*- mode: python ; coding: utf-8 -*-
import sys, os
from PyInstaller.utils.hooks import collect_submodules

# Proje kökünü sys.path'e ekle (yerel ui/core paketleri için)
project_root = os.path.abspath(os.path.dirname(SPEC)) if 'SPEC' in globals() else os.path.abspath(".")
sys.path.insert(0, project_root)

# ui ve core paketlerinin tüm alt modüllerini topla
hidden_imports = collect_submodules("ui") + collect_submodules("core")

a = Analysis(
    ['main.py'],
    pathex=[project_root],
    binaries=[],
    datas=[('config.json', '.')],
    hiddenimports=hidden_imports,
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        'torch', 'tensorflow', 'numpy', 'cv2', 'PIL', 'pytesseract',
        'speech_recognition', 'pyttsx3', 'llama_cpp', 'transformers',
        'datasets', 'sentence_transformers', 'chromadb'
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='IT-TEAM-AI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
