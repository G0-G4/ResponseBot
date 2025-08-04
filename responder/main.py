import json
from sys import exit

import schedule

from simple_license import check_expiring_license, get_current_timestamp, get_time_left
from source.ArgParser import get_args
from source.Bots import *
from source.Writers import *
from source.answerGenerators import *
from source.answerGenerators.Constants import *
from source.api.AvitoApi import AvitoApi
from source.api.AvitoChat import AvitoChat
from source.api.OzonApi import OzonApi
from source.api.WildberriesApi import WildberriesApi
from updaters import *

VERSION = 'v1.5.12'

args = get_args()
if args.version:
    print(VERSION)
    exit()

if not os.path.exists('logs'):
    os.mkdir('logs')

update_self(VERSION)

format = '| %(filename)s %(funcName)s %(lineno)d | %(levelname)s | %(message)s'
FORMATTER = logging.Formatter(format)
logging.basicConfig(format=format)
LEVEL = logging.INFO
if args.verbose:
    LEVEL = logging.DEBUG
logger = logging.getLogger('source')
logger.setLevel(LEVEL)
file = logging.FileHandler('logs/' + datetime.now().strftime('%Y-%m-%d-%H-%M-%S') + '.log',
                           encoding='utf-8')
file.setLevel(LEVEL)
file.setFormatter(FORMATTER)
logger.addHandler(file)

SETTINGS = 'settings/settings.json'
CURRENT = get_current_timestamp()

logger.info(args)
with open(SETTINGS, 'r', encoding='utf-8') as f:
    settings = json.load(f)

if args.timeleft:
    print('осталось дней - ', get_time_left(settings['email'], settings['key'], CURRENT))
    exit()

if args.shop is None:
    logger.warning('укажите магазин')
    exit()

if args.shop == 'wildberries' and not args.apikey:
    logger.warning('укажите токен api через --apikey')
    exit()

if args.shop == 'ozon':
    if not args.cookies:
        logger.warning(
            'файл cookies не указан через параметр --cookies. Закройте chrome, чтобы было возможно прочитать стандартный файл.')
    if not args.companyid:
        logger.warning('укажите id компании через --companyid')
        exit()

if not args.generator or not args.file:
    logger.warning(
        'не указан способ генерации ответов или файл источник. Проверьте опцию --file и укажите режим генерации ответов')
    exit()

if args.skipnotempty and args.skipempty:
    logger.warning("нельзя одновременно использовать skipempty и skipnotempty")
    exit()

if args.generator == 'custom':
    with open(args.file, 'r', encoding='utf-8') as f:
        script = f.read()  # loads answers and UserGenerator
        gen = compile(script, args.file, 'exec')
        exec(gen, globals(), locals())
else:
    with open(args.file, 'r', encoding='utf-8') as f:
        answers = json.load(f)

if args.cookies:
    with open(args.cookies, 'r', encoding='utf-8') as f:
        cookies = json.load(f)
        args.cookies = cookies

WRITER = {'csv': CsvWriter, 'sqlite': SqliteWriter, 'void': Writer, None: Writer}[args.writer]
match args.generator:
    case 'probabilistic':
        GENERATOR = ProbabilisticGenerator(answers, {BRAND: args.brand})
    case 'list':
        GENERATOR = ListGenerator(answers, {BRAND: args.brand})
    case 'llm':
        GENERATOR = LlmGenerator(answers, {BRAND: args.brand})
    case 'custom':
        GENERATOR = CustomGenerator(answers, {BRAND: args.brand}, UserGenerator())
    case _:
        GENERATOR = ProbabilisticGenerator(answers, {BRAND: args.brand})
API = {'wildberries': WildberriesApi, 'ozon': OzonApi, 'avito': AvitoApi, 'avitochat': AvitoChat}[args.shop]

# да я знаю, что это взламывается за 3 секунды, но продавцы не будут этим заниматься
if DEMO := not check_expiring_license(settings['email'], settings['key'], CURRENT):
    logger.warning('ключ не действителен. Используется демонстрационный режим. Ответы не будут отправлены')

iterator = API(args)
bot = Bot(
    iterator,
    GENERATOR,
    Accepter(args.fromstar, set(answers['stop_words']), args.skipcanceled, args.skipnormal, args.skipempty, args.skipnotempty),
    args.maxanswers,
    WRITER(settings['database']),
    DEMO
)

minutes = args.everyminutes
end = 0
if minutes:
    end = time.time() - 2 * minutes * 60


def process(bot):
    global end
    if minutes and time.time() - end < minutes * 60:
        logger.info('прошло не достаточное количество времени c предыдущего запуска')
        return
    proc = True
    while proc:
        logger.info('начало ' + time.strftime('%H-%M'))
        try:
            proc = bot.process()
        except KeyboardInterrupt as e:
            exit()
        except Exception as e:
            logger.exception(e)
            logger.warning(f'если настроено расписание, программа будет запущена по нему.')
            proc = False
    logger.info('конец ' + time.strftime('%H-%M'))
    end = time.time()


if __name__ == '__main__':
    process(bot)
    if minutes:
        schedule.every(minutes).minutes.do(process, bot)
        while True:
            schedule.run_pending()
            time.sleep(1)
