# version.py
""" Версия программы - единственный источник.

    Вручную меняются только MAJOR.MINOR (крупные изменения). Номер сборки - дата ГГММДД: сборок не больше
    одной в день, номер уникален и сразу говорит, от какого числа программа. Полная версия добавляет короткий
    хеш коммита (и «+», если были незакоммиченные правки) - по нему находится точный код сборки.

    Из исходников дата, хеш и признак правок берутся из git на лету. В собранном exe git нет: их перед сборкой
    записывает make_version.py в _build_info.py, который попадает в exe.

    VERSION       '2.0.261022'
    VERSION_FULL  '2.0.261022 (1a2b3c4)'
"""
import datetime
import subprocess
import sys
from pathlib import Path

MAJOR = 2
MINOR = 0

ROOT = Path(__file__).resolve().parent


def _git(*args) -> str:
    """ Вывод команды git в папке программы; '' - git недоступен или ошибка """
    try:
        res = subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, timeout=5,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        return res.stdout.strip() if res.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError):
        return ''


def git_build_info():
    """ (дата ГГММДД - сегодня, короткий хеш HEAD, есть незакоммиченные правки отслеживаемых файлов) """
    commit = _git('rev-parse', '--short', 'HEAD')
    dirty = bool(commit and _git('status', '--porcelain', '--untracked-files=no'))
    return datetime.date.today().strftime('%y%m%d'), commit, dirty


def _build_info():
    if getattr(sys, 'frozen', False):  # собранный exe: данные сборки записал make_version.py
        try:
            import _build_info as bi
            return bi.BUILD_DATE, bi.COMMIT, bi.DIRTY
        except ImportError:
            pass
    return git_build_info()


def version_strings(build_date: str, commit: str, dirty: bool):
    """ (VERSION, VERSION_FULL) по данным сборки """
    version = f'{MAJOR}.{MINOR}.{build_date}'
    full = f'{version} ({commit}{"+" if dirty else ""})' if commit else version
    return version, full


BUILD_DATE, COMMIT, DIRTY = _build_info()
VERSION, VERSION_FULL = version_strings(BUILD_DATE, COMMIT, DIRTY)
