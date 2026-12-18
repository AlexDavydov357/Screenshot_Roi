# make_version.py
""" Подготовка версии к сборке exe - запускать перед pyinstaller (из build_exe.bat).

    1. _build_info.py - дата сборки ГГММДД, хеш коммита, признак незакоммиченных правок (в exe нет git).
    2. file_version_info.txt - версия в свойствах exe (Свойства → Подробно), для EXE(version=...) в spec.
    3. git-тег v<версия> на текущий коммит (повторная сборка в тот же день переставляет тег).

    Печатает VERSION последней строкой. Код возврата 0; ошибки git - предупреждения, сборку не останавливают.
"""
from pathlib import Path

import version as v

ROOT = Path(__file__).resolve().parent


def write_build_info(build_date: str, commit: str, dirty: bool) -> None:
    (ROOT / '_build_info.py').write_text(
        '# _build_info.py - создаётся make_version.py перед сборкой, вручную не править\n'
        f'BUILD_DATE = {build_date!r}\n'
        f'COMMIT = {commit!r}\n'
        f'DIRTY = {dirty!r}\n', encoding='utf-8')


def write_file_version(version: str, full: str) -> None:
    """ Ресурс версии Windows (формат VSVersionInfo PyInstaller): числа - MAJOR, MINOR, ГГММДД нельзя
    (каждое не больше 65535), поэтому дата разбита на ГГММ и ДД """
    d = version.split('.')[2]
    nums = (v.MAJOR, v.MINOR, int(d[:4]), int(d[4:]))
    (ROOT / 'file_version_info.txt').write_text(f'''# file_version_info.txt - создаётся make_version.py
VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('041904B0', [
      StringStruct('CompanyName', 'Давыдов А.Н.'),
      StringStruct('FileDescription', 'Screenshot ROI Tool'),
      StringStruct('FileVersion', '{version}'),
      StringStruct('ProductName', 'Screenshot ROI Tool'),
      StringStruct('ProductVersion', '{full}'),
      StringStruct('OriginalFilename', 'screenshot_roi.exe')])]),
    VarFileInfo([VarStruct('Translation', [0x0419, 1200])])
  ]
)
''', encoding='utf-8')


def main() -> str:
    build_date, commit, dirty = v.git_build_info()
    version, full = v.version_strings(build_date, commit, dirty)
    write_build_info(build_date, commit, dirty)
    write_file_version(version, full)
    if not commit:
        print('[make_version] git недоступен: хеша и тега не будет')
    else:
        if dirty:
            print('[make_version] ВНИМАНИЕ: есть незакоммиченные правки - в версии будет «+», тег на последний коммит')
        tag = f'v{version}'
        if v._git('tag', '-f', tag) == '' and not v._git('rev-parse', '-q', '--verify', f'refs/tags/{tag}'):
            print(f'[make_version] тег {tag} не поставлен')
        else:
            print(f'[make_version] тег {tag} -> {commit}')
    print(f'[make_version] версия {full}')
    print(version)
    return version


if __name__ == '__main__':
    main()
