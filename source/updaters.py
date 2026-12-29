import logging
import os
import sys
import time

import requests

logger = logging.getLogger('source')

RELEASES_URL = 'https://api.github.com/repos/G0-G4/ResponseBot/releases/latest'
EXE_NAME = 'main.exe'
_HEADERS = {
    'Accept': 'application/vnd.github+json',
    'User-Agent': 'ResponseBot',
}


def update_self(current_version: str) -> None:
    """Сообщить о новом релизе. Скачать сборку может только Windows-exe."""
    try:
        response = requests.get(RELEASES_URL, headers=_HEADERS, timeout=30)
        response.raise_for_status()
        data = response.json()
        latest = data['tag_name']
        if not need_update(current_version, latest):
            return
        print('есть более новая версия.', latest, 'текущая -', current_version)
        print('Информация о новой версии:')
        print(data.get('body') or '')
        if not _can_install_windows_build():
            print('Сборка публикуется для Windows:', data.get('html_url') or '')
            return
        print('Загрузить обновление?')
        if input('введите да/нет >> ').lower().strip() != 'да':
            return
        _install_windows_build(current_version, data)
    except Exception as error:
        logger.error(error)
        logger.warning('не удалось произвести обновление')


def need_update(current: str, new: str) -> bool:
    return _version(new) > _version(current)


def _version(value: str) -> tuple[int, ...]:
    value = value.strip()
    if value[:1] in ('v', 'V'):
        value = value[1:]
    return tuple(int(part) for part in value.split('.'))


def _can_install_windows_build() -> bool:
    return sys.platform == 'win32' and getattr(sys, 'frozen', False)


def _windows_exe_path() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(sys.executable)), EXE_NAME)


def _install_windows_build(current_version: str, data: dict) -> None:
    assets = [asset for asset in data.get('assets', []) if asset.get('name') == EXE_NAME]
    if not assets:
        logger.warning('в релизе нет main.exe')
        return
    print('скачивание новой версии')
    response = requests.get(assets[0]['browser_download_url'], headers=_HEADERS, timeout=120)
    if response.status_code != 200:
        logger.warning('не удалось произвести обновление')
        return
    exe_path = _windows_exe_path()
    directory = os.path.dirname(exe_path)
    backup = os.path.join(directory, 'main' + current_version + '_' + str(int(time.time())) + '.exe')
    os.rename(exe_path, backup)
    with open(exe_path, mode='wb') as exe_file:
        exe_file.write(response.content)
    notes = os.path.join(directory, 'update' + data['tag_name'] + '.txt')
    with open(notes, mode='w', encoding='utf-8') as notes_file:
        notes_file.write(data.get('body') or '')
    logger.warning('обновление завершено, перезапустите программу')
