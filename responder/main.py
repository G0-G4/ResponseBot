import argparse
import json
import time
import time
from os.path import exists

# import schedule
from selenium.common.exceptions import NoSuchWindowException

from src.Bots import *
from src.Pages import *


parser = argparse.ArgumentParser(description='Bot for automatic answering comments on e-shops')
# pause_duration = parser.add_mutually_exclusive_group(required=True)
# pause_duration.add_argument(
#     '--minutes', '-m',
#     type = int,
#     metavar='',
#     help = 'pause duration between answering all comments in minutes.')

# pause_duration.add_argument(
#     '--hours', '-hrs',
#     type = float,
#     metavar='',
#     help = 'pause duration between answering all comments in hours.')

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
    type=float,
    help='pause before processing one page. This pause is needed for loading the page.')

parser.add_argument(
    '--shortsleep', '-ss',
    default = 0.5,
    metavar = '',
    type = float,
    help = 'pause between answers.')

parser.add_argument(
    "--port", "-p",
    type = str,
    help = "chrome debugging port",
    default = "9222",
    metavar = ""
)

parser.add_argument(
    "--maxanswers", "-ma",
    type = float,
    help = "maximum number of answers",
    default = float("inf"),
    metavar = ""
)

# parser.add_argument(
#     "--export", "-e",
#     type = int,
#     help = "export last n days to excel",
#     metavar = ""
# )

try:
    args = parser.parse_args()
except LookupError as e:
    print(e)
    exit()

print(args)
# HOURS = args.hours
# MINUTES = args.minutes
SHOP = args.shop
LONGSLEEP = args.longsleep
SHORTSLEEP = args.shortsleep
BROWSER = args.browser
PORT = args.port
MAXANSWERS = args.maxanswers
# DAYS = args.export

SETTINGS = r'settings\settings.json'
NAME = 'wbResponder'

with open (SETTINGS, 'r', encoding='utf-8') as f:
    settings = json.load(f)

def update_setting(key, value):
    global settings
    settings[key] = value
    with open (SETTINGS, 'w', encoding='utf-8') as f:
        json.dump(settings, f)


PAGE = {"wildberries": WbPage, "ozon": OzPage}[SHOP]
CONSTANTS = {"wildberries": wb, "ozon": oz}[SHOP]

page = PAGE(
    url = settings[SHOP]['url'],
    driver_path = settings['drivers'][BROWSER],
    browser = BROWSER, 
    port = PORT,
    longsleep = LONGSLEEP,
    shortsleep = SHORTSLEEP)
bot = Bot(page, settings[SHOP]['answers'], MAXANSWERS, settings['database'])
# if not exists(settings[SHOP]['cookies']):
#     page.log_in()
#     input('input anything after logging in')
#     page.save_cookies(settings[SHOP]['cookies'])
# else:
#     bot.authorize(settings[SHOP]['cookies']) 



def process(page, bot):
    proc = True
    while proc:
        print('process start')
        print(time.strftime('%H-%M'))
        try:
            if SHOP == 'wildberries':
                page.refresh()
            proc = bot.process()
        except (NoSuchWindowException) as e:
            exit()
        except Exception as e:
            print('[ERRROR]')
            print(f'{e=}, {type(e)=}')
        finally:
            bot.commit_db()
        print(time.strftime('%H-%M'))

# if MINUTES:
#     schedule.every(MINUTES).minutes.do(process, page, bot)
# elif HOURS:
#     schedule.every(HOURS).hours.do(process, page, bot) 

try:
    process(page, bot)
    # while True:
    #     schedule.run_pending()
except KeyboardInterrupt as e:
    bot.commit_db()
    exit()
