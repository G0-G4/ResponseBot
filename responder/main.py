import argparse
import json
import time
import time
import logging
from os.path import exit

from selenium.common.exceptions import NoSuchWindowException

from src.Bots import *
from src.Pages import *

FORMAT = "[%(filename)s %(funcName)s] %(message)s"
logging.basicConfig(format=FORMAT, level=logging.INFO)
parser = argparse.ArgumentParser(description='Bot for automatic answering comments on e-shops')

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

try:
    args = parser.parse_args()
except LookupError as e:
    logging.error(e)
    exit()

logging.debug(args)
SHOP = args.shop
LONGSLEEP = args.longsleep
SHORTSLEEP = args.shortsleep
BROWSER = args.browser
PORT = args.port
MAXANSWERS = args.maxanswers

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

def process(page, bot):
    proc = True
    while proc:
        logging.info('process start')
        logging.info(time.strftime('%H-%M'))
        try:
            if SHOP == 'wildberries':
                page.refresh()
            proc = bot.process()
        except (NoSuchWindowException) as e:
            exit()
        except Exception as e:
            logging.error(f'{e=}, {type(e)=}')
        finally:
            bot.commit_db()
        logging.info(time.strftime('%H-%M'))

try:
    process(page, bot)
except KeyboardInterrupt as e:
    bot.commit_db()
    exit()