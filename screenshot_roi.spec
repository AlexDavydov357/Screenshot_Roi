# -*- mode: python ; coding: utf-8 -*-
# Сборка exe (onefile, без консоли): build_exe.bat (или pyinstaller --noconfirm screenshot_roi.spec)
# Запускать из окружения conda «excel». Перед сборкой make_version.py (его вызывает build_exe.bat)
# пишет _build_info.py и file_version_info.txt.
# Имя: dist/screenshot_roi_v<VERSION из version.py>.exe; если такой файл уже есть — _2, _3 ...
import os
import sys
from pathlib import Path

# Модули conda (_ctypes, pyexpat, ...) зависят от DLL в <окружение>\Library\bin (ffi.dll, libexpat.dll, ...).
# Без этой папки в PATH PyInstaller их не находит и не кладёт в exe, а exe падает:
# «DLL load failed while importing _ctypes». PATH меняется только для процесса сборки.
CONDA_BIN = os.path.join(sys.prefix, 'Library', 'bin')
if os.path.isdir(CONDA_BIN):
    os.environ['PATH'] = CONDA_BIN + os.pathsep + os.environ.get('PATH', '')

ROOT = Path(SPECPATH)
DIST = Path(DISTPATH)

# --- имя exe по версии программы
sys.path.insert(0, str(ROOT))
import version as _ver
version = _ver.VERSION
exe_name = f'screenshot_roi_v{version}'
n = 2
while (DIST / f'{exe_name}.exe').exists():
    exe_name = f'screenshot_roi_v{version}_{n}'
    n += 1
print(f'[spec] exe: {DIST / exe_name}.exe')

a = Analysis(
    ['screenshot_roi.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['_build_info'],  # данные сборки для version.py (импорт внутри функции)
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name=exe_name,
    version=str(ROOT / 'file_version_info.txt') if (ROOT / 'file_version_info.txt').exists() else None,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['images/screen_shot_icon_32.ico'],
)
