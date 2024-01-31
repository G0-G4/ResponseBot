import requests
import platform
import zipfile
import os
import re
import time
from sys import exit
import logging

def update_chrome_drive(driver_folder, msg):
    try:
        tmp = 'chromeDriver.zip'
        match = re.match('.* version is (\d+\.\d+\.\d+\.\d+)', msg, re.DOTALL)
        if 'version' in msg and match and len(match.groups()) == 1:
            version = match.group(1)
            response = download_for_version(version)
        else:
            response = download_latest()
        with open(tmp, mode='wb') as file:
            file.write(response.content)
        with zipfile.ZipFile(tmp, 'r') as zip_ref:
            zip_ref.extractall(driver_folder)
        os.remove(tmp)
    except Exception as e:
        logging.error(e)
        print('при обновление драйвера что-то пошло не так')

def download_latest():
    url = 'https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json'
    bit_depth = get_bit_depth()
    response = requests.get(url)
    data = response.json()
    url = list(filter(lambda x: x['platform'] == bit_depth ,data['channels']['Stable']['downloads']['chromedriver']))[0]['url']
    return requests.get(url)
    
def download_for_version(version):
    version = '.'.join(version.split('.')[:2])
    url = 'https://googlechromelabs.github.io/chrome-for-testing/known-good-versions-with-downloads.json'
    bit_depth = get_bit_depth()
    res = requests.get(url).json()
    versions = list(filter(lambda x: x['version'].startswith(version), res['versions']))
    url = list(filter(lambda x: x['platform'] == bit_depth ,versions[-1]['downloads']['chromedriver']))[0]['url']
    return requests.get(url)

def get_bit_depth():
    bit_depth = platform.architecture()[0]
    if bit_depth == '64bit':
       return 'win64'
    else:
        return 'win32'

def update_self(current_version):
    try:
        s = requests.Session()
        response = s.get('https://api.github.com/repos/G0-G4/ResponseBot/releases/latest')
        data = response.json()
        if current_version != data['tag_name']:
            print('есть более новая версия.', data['tag_name'], 'текущая -', current_version)
            print('Информация о новой версии:') #TODO сохранять сообщение в файл
            print(data['body'])
            print('Загрузить обновление?')
            ans = input('введите да/нет >> ')
            if(ans.lower().strip() == 'да'):
                print('скачивание новой версии')
                url = list(filter(lambda x : x['name'] == 'main.exe', data['assets']))[0]['browser_download_url']
                response = s.get(url)
                if (response.status_code == 200):
                    os.rename('main.exe', 'main' + current_version + '_' + str(int(time.time())) + '.exe')
                    with open('main.exe', mode='wb') as file:
                        file.write(response.content)
                    with open('update' + data['tag_name'] + '.txt', mode='w', encoding='utf-8') as file:
                        file.write(data['body'])
                    print('обновление завершено, перезапустите программу')
                else:
                    print('не удалось произвести обновление')
                exit()
    except Exception as e:
        logging.debug(e)
        print('при обновлении что-то пошло не так')
        exit()
