from classes.Bots.Bots import *
from classes.Pages.Pages import *
from classes.Pages.Constants import WbConstants as wb, OzConstants as oz
from selenium.common.exceptions import NoSuchWindowException, WebDriverException
import json
import schedule
import argparse
import time
from os.path import exists


class CheckShop(argparse.Action):
    def __init__(self, option_strings, dest, nargs=None, **kwargs):
        self.shops = ['wb', 'oz']
        super().__init__(option_strings, dest, **kwargs)

    def __call__(self, parser, namespace, values, option_string=None):
        if values not in self.shops:
            raise LookupError('shop not found. Should be from list: ' + ' '.join(self.shops))
        setattr(namespace, self.dest, values)


parser = argparse.ArgumentParser(description='Bot for automatic answering comments on e-shops')
pause_duration = parser.add_mutually_exclusive_group(required=True)
pause_duration.add_argument(
    '-m',
    metavar='minutes',
    type = int,
    help = 'pause duration between answering all comments in minutes.')

pause_duration.add_argument(
    '-H',
    metavar='hours',
    type = int,
    help = 'pause duration between answering all comments in hours.')

parser.add_argument(
    'shop',
    metavar='shop',
    type=str,
    action=CheckShop,
    help='enter e-shop name wb: wildberries, oz: ozon')

parser.add_argument(
    '-s',
    '--sleep',
    default=5,
    metavar='sleep',
    type=int,
    help='pause before processing one page. This pause is needed for loading page.')

try:
    args = parser.parse_args()
except LookupError as e:
    print(e)
    exit()

print(args)
HOURS = args.H
MINUTES = args.m
SHOP = args.shop
SLEEP = args.sleep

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
            # process(page, bot)
        print(time.strftime('%H-%M'))

PAGE = {"wb": WbPage, "oz": OzPage}[SHOP]
BOT = {"wb": WbBot, "oz": OzBot}[SHOP]
CONSTANTS = {"wb": wb, "oz": oz}[SHOP]

page = PAGE(CONSTANTS.URL, settings['driver'], settings['browser'])
bot = BOT(page, settings['answers'], SLEEP)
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