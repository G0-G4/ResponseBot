import argparse
import json
import time
import time
import logging
import platform
import os
from selenium.common.exceptions import WebDriverException

from source.Bots import *
from source.Pages import *
from source.Accepter import Accepter
from source.Writers import *
from updaters import *

FORMAT = '| %(filename)s %(funcName)s %(lineno)d | %(levelname)s | %(message)s'
logging.basicConfig(format=FORMAT, level=logging.DEBUG)
parser = argparse.ArgumentParser(description='Bot for automatic answering comments on e-shops')

shop_select = parser.add_mutually_exclusive_group(required=True)
shop_select.add_argument(
    '--wildberries', '-wb', 
    action='store_const',
    const='wildberries',
    dest='shop')
shop_select.add_argument(
    '--ozon', '-oz',
    action='store_const',
    const='ozon',
    dest='shop')

writer_select = parser.add_mutually_exclusive_group(required=True)
writer_select.add_argument(
    "--csv",
    action='store_const',
    const='csv',
    dest='writer'
)
writer_select.add_argument(
    "--sqlite",
    action='store_const',
    const='sqlite',
    dest='writer'
)
writer_select.add_argument(
    "--void",
    action='store_const',
    const='void',
    dest='writer'
)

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
    '--port', '-p',
    type = str,
    help = 'chrome debugging port',
    default = '9222',
    metavar = ''
)

parser.add_argument(
    '--maxanswers', '-ma',
    type = float,
    help = 'maximum number of answers',
    default = float('inf'),
    metavar = ''
)

parser.add_argument(
    '--fromstar', '-fs',
    type = int,
    default=0,
    metavar=''
)

args = parser.parse_args()

logging.debug(args)

SETTINGS = r'settings\settings.json'

with open (SETTINGS, 'r', encoding='utf-8') as f:
    settings = json.load(f)

with open (settings[args.shop]['answers'], 'r', encoding='utf-8') as f:
    answers = json.load(f)


PAGE = {'wildberries': WbPage, 'ozon': OzPage}[args.shop]
CONSTANTS = {'wildberries': wb, 'ozon': oz}[args.shop]
WRITER = {'csv': CsvWriter, 'sqlite': SqliteWriter, 'void': Writer}[args.writer]
if platform.architecture()[0] == '64bit':
    DRIVER = settings['driver_folder'] + 'chromedriver-win64/chromedriver.exe'
else:
    DRIVER = settings['driver_folder'] + 'chromedriver-win32/chromedriver.exe'

try:
    page = PAGE(
        url = settings[args.shop]['url'],
        driver_path = DRIVER,
        port = args.port,
        longsleep = args.longsleep,
        shortsleep = args.shortsleep)

    bot = Bot(
        page,
        answers,
        Accepter(args.fromstar, set(answers['stop_words'])),
        args.maxanswers,
        WRITER(settings['database']),
        )
except WebDriverException as e:
    logging.error(e)
    if 'only supports Chrome version' in e.msg or 'executable needs to be in PATH' in e.msg:
        logging.warning('need to update chrome driver')
        logging.info('trying to update chrome driver')
        update_chrome_drive()
        logging.info('restart program')
        exit()

def process(bot):
    proc = True
    while proc:
        logging.info('process start')
        logging.info(time.strftime('%H-%M'))
        try:
            proc = bot.process()
        except KeyboardInterrupt as e:
            exit()
        except Exception as e:
            logging.error(f'{e=}, {type(e)=}')
        logging.info(time.strftime('%H-%M'))

if __name__ == '__main__':
    process(bot)