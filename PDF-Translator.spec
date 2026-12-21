# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

from PyInstaller.utils.hooks import collect_all

# Raiz do projeto
RAIZ = Path.cwd()

# Coleta as dependências do llama.cpp
llama_datas, llama_binaries, llama_hiddenimports = collect_all(
    "llama_cpp"
)

# Recursos estáticos do leitor PDF.js
pdfjs = RAIZ / "resources" / "pdfjs"

if not pdfjs.is_dir():
    raise FileNotFoundError(
        f"Diretório do PDF.js não encontrado: {pdfjs}"
    )

# Inclui todos os arquivos do PDF.js preservando sua estrutura.
pdfjs_datas = [
    (str(arquivo), str(arquivo.relative_to(RAIZ).parent))
    for arquivo in pdfjs.rglob("*")
    if arquivo.is_file()
]

datas = pdfjs_datas + llama_datas

hiddenimports = llama_hiddenimports

a = Analysis(
    ["app/main.py"],
    pathex=[str(RAIZ)],
    binaries=llama_binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "pytest",
        "tkinter",
        "unittest",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PDF-Translator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="PDF-Translator",
)