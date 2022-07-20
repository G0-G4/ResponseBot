from classes.Bots.Bots import WbBot
from classes.Pages.Pages import WbPage
from classes.Pages.Constants import URL
import json
import schedule
from os.path import exists



SETTINGS = r'settings\settings.json'
NAME = 'wbResponder'

with open (SETTINGS, 'r', encoding='utf-8') as f:
    settings = json.load(f)

def update_setting(key, value):
    global settings
    settings[key] = value
    with open (SETTINGS, 'w', encoding='utf-8') as f:
        json.dump(settings, f)


def process(page, bot):
    print('process start')
    page.refresh()
    try:
        bot.process()
    except Exception as e:
        print('[ERRROR]')
        print(f'{e=}, {type(e)=}')

        
page = WbPage(URL, settings['driver'], settings['browser'])
bot = WbBot(page, settings['answers'])
if not exists(settings['cookies']):
    page.log_in()
    input('input anything after logging in')
    page.save_cookies(settings['cookies'])
bot.authorize(settings['cookies'])

schedule.every(10).minutes.do(process, page, bot)

while True:
    schedule.run_pending()