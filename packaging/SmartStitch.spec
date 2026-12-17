# -*- mode: python ; coding: utf-8 -*-

import os

# Paths are resolved from the repository root so the spec works no matter
# which directory `pyinstaller` is invoked from.
REPO_ROOT = os.path.dirname(SPECPATH)  # noqa: F821 - SPECPATH is provided by PyInstaller

block_cipher = None

# PyInstaller COLLECT TOC entries are (destination, source, typecode).
additional_files = [
    (
        "smartstitch/gui/layout.ui",
        os.path.join(REPO_ROOT, "src", "smartstitch", "gui", "layout.ui"),
        "DATA",
    ),
    (
        "smartstitch/gui/assets/CheckboxHighlight.svg",
        os.path.join(
            REPO_ROOT, "src", "smartstitch", "gui", "assets", "CheckboxHighlight.svg"
        ),
        "DATA",
    ),
    (
        "assets/SmartStitchLogo.ico",
        os.path.join(REPO_ROOT, "assets", "SmartStitchLogo.ico"),
        "DATA",
    ),
]

a = Analysis(
    [os.path.join(REPO_ROOT, "SmartStitchGUI.py")],
    pathex=[os.path.join(REPO_ROOT, "src")],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="SmartStitch",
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
    icon=os.path.join(REPO_ROOT, "assets", "SmartStitchLogo.ico"),
)
coll = COLLECT(
    exe,
    a.binaries + additional_files,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="SmartStitch",
)
