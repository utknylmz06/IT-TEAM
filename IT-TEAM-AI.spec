# -*- mode: python ; coding: utf-8 -*-
import sys, os
from PyInstaller.utils.hooks import collect_submodules

sys.path.insert(0, os.path.abspath('.'))

hidden_imports = collect_submodules('ui') + collect_submodules('core')

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[('config.json', '.'), ('assets/icon.png', 'assets')],
    hiddenimports=hidden_imports,
    excludes=[
        'torch', 'tensorflow', 'numpy', 'cv2', 'PIL', 'pytesseract',
        'speech_recognition', 'pyttsx3', 'llama_cpp', 'transformers',
        'datasets', 'sentence_transformers', 'chromadb'
    ],
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='IT-TEAM-AI',
    console=False,
    icon='assets/icon.ico',
)
