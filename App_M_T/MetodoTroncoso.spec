# -*- mode: python ; coding: utf-8 -*-
# MetodoTroncoso.spec - Configuración para PyInstaller

block_cipher = None

# Definir todos los archivos de datos (imágenes)
datas = [
    ('images', 'images'),  # Incluir toda la carpeta images
    ('modules', 'modules'),  # Incluir módulos si existen
]

# Módulos ocultos que PyInstaller podría no detectar automáticamente
hiddenimports = [
    'PIL._tkinter_finder',  # Para PIL con Tkinter
    'tkinter',
    'tkinter.messagebox',
    'tkinter.ttk',
    'tkinter.font',
    'sqlite3',
    'hashlib',
    'datetime',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'pandas'],  # Excluir librerías no usadas
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MetodoTroncoso',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # False para no mostrar consola (app GUI)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Aquí puedes agregar 'icono.ico' si tienes uno
)
