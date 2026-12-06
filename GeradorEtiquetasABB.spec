# -*- mode: python ; coding: utf-8 -*-
# Gerar o executável:  pyinstaller GeradorEtiquetasABB.spec
from PyInstaller.utils.hooks import collect_data_files

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('modelo_etiqueta.docx', '.'),
        ('app/views/estilo.qss', 'app/views'),
        ('app/views/icone.ico', 'app/views'),  # ícone da janela
        *collect_data_files('docxcompose'),  # XMLs usados ao juntar o lote
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='GeradorEtiquetasABB',
    icon='app/views/icone.ico',  # ícone do arquivo .exe
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX pode corromper as DLLs do Qt e atrai alerta de antivírus
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
