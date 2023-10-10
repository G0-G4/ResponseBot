import requests
import platform
import zipfile
import os
from sys import exit
import logging

def update_chrome_drive():
    try:
        tmp = 'chromeDriver.zip'
        bit_depth = platform.architecture()[0]
        if bit_depth == '64bit':
            bit_depth = 'win64'
        else:
            bit_depth = 'win32'
        response = requests.get('https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json')
        data = response.json()
        url = list(filter(lambda x: x['platform'] == bit_depth ,data['channels']['Stable']['downloads']['chromedriver']))[0]['url']
        response = requests.get(url)
        with open(tmp, mode='wb') as file:
            file.write(response.content)
        with zipfile.ZipFile(tmp, 'r') as zip_ref:
            zip_ref.extractall('chromeDriver')
        os.remove(tmp)
    except Exception as e:
        logging.error(e)
        print('при обновление драйвера что-то пошло не так')

def update_self():
    try:
        current_version = 'v1.0.0'
        s = requests.Session()
        response = s.get('https://api.github.com/repos/G0-G4/ResponseBot/releases/latest')
        data = response.json()
        if current_version != data['tag_name']:
            print('есть более новая версия.', data['tag_name'], 'текущая -', current_version)
            print('Информация о новой версии:')
            print(data['body'])
            print('Загрузить обновление?')
            ans = input('введите да/нет >> ')
            if(ans.lower().strip() == 'да'):
                print('скачивание новой версии')
                url = list(filter(lambda x : x['name'] == 'main.exe', data['assets']))[0]['browser_download_url']
                response = s.get(url)
                if (response.status_code == 200):
                    os.rename('main.exe', 'main_old.exe')
                    with open('main.exe', mode='wb') as file:
                        file.write(response.content)
                    print('обновление завершено, перезапустите программу')
                    exit()
                else:
                    print('не удалось произвести обновление')
    except Exception as e:
        logging.error(e)
        print('при обновлении что-то пошло не так')