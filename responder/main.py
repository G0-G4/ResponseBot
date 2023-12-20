import json
import time
import datetime
import time
import logging
import platform
import schedule
import os
from selenium.common.exceptions import WebDriverException
from sys import exit

from source.Bots import *
from source.Pages import *
from source.Accepter import Accepter
from source.Writers import *
from source.api.WildberriesApi import WildberriesApi
from source.api.OzonApi import OzonApi
from source.AnswerGenerator import *
from source.ArgParser import get_args
from updaters import *
from simple_license import check_expiring_license, get_current_timestamp, get_time_left

VERSION = 'v1.1.1'

if not os.path.exists('logs'):
    os.mkdir('logs')

update_self(VERSION)

FORMATTER = logging.Formatter('| %(filename)s %(funcName)s %(lineno)d | %(levelname)s | %(message)s')
LEVEL = logging.INFO
logger = logging.getLogger('source')
logger.setLevel(LEVEL)
ch = logging.StreamHandler()
file = logging.FileHandler('logs/' + datetime.now().strftime('%Y%m%d-%H-%M-%S') + '.log', encoding='utf-8')
ch.setLevel(LEVEL)
ch.setFormatter(FORMATTER)
file.setLevel(LEVEL)
file.setFormatter(FORMATTER)
logger.addHandler(ch)
logger.addHandler(file)

args = get_args()

logger.debug(args)

if args.version:
    print(VERSION)
    exit()

SETTINGS = r'settings\settings.json'
CURRENT = get_current_timestamp()

with open (SETTINGS, 'r', encoding='utf-8') as f:
    settings = json.load(f)

if args.timeleft:
    print('осталось дней - ', get_time_left(settings['email'], settings['key'], CURRENT))
    exit()

if (args.shop == None):
    logger.warning('укажите магазин')
    exit()

with open (settings[args.shop]['answers'], 'r', encoding='utf-8') as f:
    answers = json.load(f)

if args.cookies:
    with open (args.cookies, 'r', encoding='utf-8') as f:
        cookies = json.load(f)

PAGE = {'wildberries': WbPage, 'ozon': OzPage}[args.shop]
CONSTANTS = {'wildberries': wb, 'ozon': oz}[args.shop]
WRITER = {'csv': CsvWriter, 'sqlite': SqliteWriter, 'void': Writer, None: Writer}[args.writer]
GENERATOR = {'probabilistic': ProbabilisticGenerator, 'list': ListGenerator, None: ProbabilisticGenerator}[args.generator]
API = {'wildberries': WildberriesApi, 'ozon': OzonApi}[args.shop]

if args.answers:
    Bot(None, GENERATOR(answers), None, 0, None).example_answers()
    exit()

# да я знаю, что это взламывается за 3 секунды, но продавцы не будут этим заниматься
if DEMO := not check_expiring_license(settings['email'], settings['key'], CURRENT):
    logger.warning('ключ не действителен. Используется демонстрационный режим. Ответы не будут отправлены')
    # exit()

if platform.architecture()[0] == '64bit':
    DRIVER = settings['driver_folder'] + '/chromedriver-win64/chromedriver.exe'
else:
    DRIVER = settings['driver_folder'] + '/chromedriver-win32/chromedriver.exe'

try:
    if not args.api:
        iterator = PAGE(
            driver_path = DRIVER,
            port = args.port,
            longsleep = args.longsleep,
            shortsleep = args.shortsleep)
    else:
        iterator = API(cookies, args)

    bot = Bot(
        iterator,
        GENERATOR(answers),
        Accepter(args.fromstar, set(answers['stop_words'])),
        args.maxanswers,
        WRITER(settings['database']),
        DEMO
        )
except WebDriverException as e:
    logger.error(e)
    if ('only supports Chrome version' in e.msg or
        'executable needs to be in PATH' in e.msg or
        'Unable to locate or obtain driver for chrome' in e.msg):
        print('необходимо скачать драйвер')
        print(e.msg)
        print('попытка скачать драйвер')
        update_chrome_drive(settings['driver_folder'], e.msg)
        print('перезапустите программу.')
        exit()

minutes = args.everyminutes
end = 0
if minutes:
    end = time.time() - 2 * minutes * 60
def process(bot, api):
    global end
    if minutes and time.time() - end < minutes * 60:
        logger.info('прошло не достаточное количество времени')
        return
    retries = 2
    fails = 0
    proc = True
    while proc and fails < retries:
        logger.info('начало ' + time.strftime('%H-%M'))
        try:
            proc = bot.process()
            fails = 0
        except KeyboardInterrupt as e:
            exit()
        except Exception as e:
            fails += 1
            logger.exception(e)
            logger.warning('произошла ошибка, пробую обновить страницу и начать заново')
            if not api:
                iterator.refresh()
    if fails >= retries:
        logger.warning(f'Произошло больше {retries} ошибок подряд. Программа остановлена.')
    logger.info('конец' + time.strftime('%H-%M'))
    end = time.time()

if __name__ == '__main__':
    process(bot, args.api)
    if minutes:
        schedule.every(minutes).minutes.do(process, bot, args.api)
        while True:
            schedule.run_pending()
            time.sleep(1)