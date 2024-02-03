import requests
import platform
import zipfile
import os
import re
import time
from sys import exit
import logging

def update_self(current_version):
    try:
        s = requests.Session()
        response = s.get('https://api.github.com/repos/G0-G4/ResponseBot/releases/latest')
        data = response.json()
        if need_update(current_version, data['tag_name']):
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

def need_update(curr, new): 
    curr = curr.split('.')
    new = new.split('.')
    curr[0] = curr[0][1:]
    new[0] = new[0][1:]
    curr = tuple(map(int, curr))
    new = tuple(map(int, new))
    return new > curr
    