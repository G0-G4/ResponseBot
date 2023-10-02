import requests
import platform
import zipfile
import os

def update_chrome_drive():
    tmp = 'chromeDriver.zip'
    bit_depth = platform.architecture()[0]
    if bit_depth == '64bit':
        bit_depth = 'win64'
    else:
        bit_depth = 'win32'
    response = requests.get('https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json')
    data = response.json()
    url = list(filter(lambda x: x['platform'] == bit_depth ,data['channels']['Stable']['downloads']['chromedriver']))[0]['url']
    print(url)
    response = requests.get(url)
    with open(tmp, mode="wb") as file:
        file.write(response.content)
    with zipfile.ZipFile(tmp, 'r') as zip_ref:
        zip_ref.extractall('chromeDriver')
    os.remove(tmp)

def update_self():
    ...

if __name__ == '__main__':
    update_chrome_drive()