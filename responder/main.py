from src.Bots import *
from src.Pages import *
import src.WbConstants as wb, src.OzConstants as oz
from selenium.common.exceptions import NoSuchWindowException, WebDriverException
import json
import schedule
import argparse
import time
from os.path import exists

parser = argparse.ArgumentParser(description='Bot for automatic answering comments on e-shops')
pause_duration = parser.add_mutually_exclusive_group(required=True)
pause_duration.add_argument(
    '--minutes', '-m',
    type = int,
    metavar='',
    help = 'pause duration between answering all comments in minutes.')

pause_duration.add_argument(
    '--hours', '-hrs',
    type = float,
    metavar='',
    help = 'pause duration between answering all comments in hours.')

browser_select = parser.add_mutually_exclusive_group(required=True)
browser_select.add_argument(
    '--firefox','-f',
    action="store_const",
    const="firefox",
    dest="browser")
browser_select.add_argument(
    '--chrome', '-c',
    action="store_const",
    const="chrome",
    dest="browser",
    help = "chrome is used in debug mode. Launch it first")

shop_select=parser.add_mutually_exclusive_group(required=True)
shop_select.add_argument(
    '--wildberries', '-wb', 
    action="store_const",
    const="wildberries",
    dest="shop")
shop_select.add_argument(
    '--ozon', '-oz',
    action="store_const",
    const="ozon",
    dest="shop")

parser.add_argument(
    '--longsleep', '-s',
    default=5,
    metavar='',
    type=int,
    help='pause before processing one page. This pause is needed for loading the page.')

try:
    args = parser.parse_args()
except LookupError as e:
    print(e)
    exit()

print(args)
HOURS = args.hours
MINUTES = args.minutes
SHOP = args.shop
LONGSLEEP = args.longsleep
BROWSER = args.browser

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
    proc = True
    while proc:
        print('process start')
        print(time.strftime('%H-%M'))
        try:
            page.refresh()
            proc = bot.process()
        except (NoSuchWindowException) as e:
            exit()
        except Exception as e:
            print('[ERRROR]')
            print(f'{e=}, {type(e)=}')
        print(time.strftime('%H-%M'))

PAGE = {"wildberries": WbPage, "ozon": OzPage}[SHOP]
BOT = {"wildberries": WbBot, "ozon": OzBot}[SHOP]
CONSTANTS = {"wildberries": wb, "ozon": oz}[SHOP]

page = PAGE(CONSTANTS.URL, settings['drivers'][BROWSER], BROWSER)
bot = BOT(page, settings['answers'], LONGSLEEP)
if not exists(settings['cookies'][SHOP]):
    page.log_in()
    input('input anything after logging in')
    page.save_cookies(settings['cookies'][SHOP])
else:
    bot.authorize(settings['cookies'][SHOP]) 

if MINUTES:
    schedule.every(MINUTES).minutes.do(process, page, bot)
elif HOURS:
    schedule.every(HOURS).hours.do(process, page, bot) 

try:
    process(page, bot)
    while True:
        schedule.run_pending()
except KeyboardInterrupt as e:
    exit()