import argparse


def get_args():
    parser = argparse.ArgumentParser(description='программа для автоматизации отзывов на маркетплейсах')

    shop_select = parser.add_mutually_exclusive_group()
    shop_select.add_argument(
        '--wildberries', '-wb',
        action='store_const',
        help='режим работы с wildberries',
        const='wildberries',
        dest='shop')
    shop_select.add_argument(
        '--ozon', '-oz',
        action='store_const',
        help='режим работы с ozon',
        const='ozon',
        dest='shop')
    shop_select.add_argument(
        '--avito', '-av',
        action='store_const',
        help='режим работы с avito',
        const='avito',
        dest='shop')
    shop_select.add_argument(
        '--avitochat', '-avc',
        action='store_const',
        help='режим работы с чатами авито',
        const='avitochat',
        dest='shop')

    writer_select = parser.add_mutually_exclusive_group()
    writer_select.add_argument(
        "--csv",
        action='store_const',
        help='сохранять отзывы и ответы в csv файл',
        const='csv',
        dest='writer'
    )
    writer_select.add_argument(
        "--sqlite",
        action='store_const',
        help='сохранять отзывы и ответы в db файл. Может быть открыт, например с помощью sqlitebrowser ',
        const='sqlite',
        dest='writer'
    )
    writer_select.add_argument(
        "--void",
        action='store_const',
        help='не сохранять отзывы и ответы',
        const='void',
        dest='writer'
    )

    generator_select = parser.add_mutually_exclusive_group()
    generator_select.add_argument(
        "--probabilistic",
        action='store_const',
        help='составление отзыва из частей.',
        const='probabilistic',
        dest='generator'
    )
    generator_select.add_argument(
        "--fromlist",
        action='store_const',
        help='выбирает отзывы из списка.',
        const='list',
        dest='generator'
    )
    generator_select.add_argument(
        "--llm",
        action='store_const',
        help='генерирует ответ с помощью GigaChat.',
        const='llm',
        dest='generator'
    )
    generator_select.add_argument(
        "--custom",
        action='store_const',
        const='custom',
        dest='generator',
        help='генерация с помощью своего скрипта. Путь до скрипта передается через --file'
    )

    parser.add_argument(
        "--file",
        type=str,
        help='путь до файла с шаблонами ответов для генерации ответов или скрипта в случае --custom'
    )

    parser.add_argument(
        '--shortsleep', '-ss',
        default=0.5,
        metavar='',
        type=float,
        help='пауза между ответами.')

    parser.add_argument(
        '--maxanswers', '-ma',
        type=float,
        help='максимальное количество ответов',
        default=float('inf'),
        metavar=''
    )

    parser.add_argument(
        '--fromstar', '-fs',
        type=int,
        help='оценка с которой начинать обработку.',
        default=0,
        metavar=''
    )

    parser.add_argument(
        '--version',
        action='store_true',
        help='показать текущую версию',
    )

    parser.add_argument(
        '--win-test',
        action='store_true',
        help='проверить импорты и вшитые в сборку файлы, затем выйти',
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='сформировать ответы без отправки на маркетплейс'
    )

    parser.add_argument(
        '--companyid',
        type=str,
        help='id компании ozon',
        metavar=''
    )

    parser.add_argument(
        '--cookies',
        type=str,
        help='путь до cookies',
        metavar=''
    )

    parser.add_argument(
        '--apikey',
        type=str,
        help='api токен',
        metavar=''
    )

    parser.add_argument(
        '--everyminutes',
        type=float,
        help='пауза между запусками в минутах',
        metavar=''
    )

    parser.add_argument(
        '--brand',
        type=str,
        help='название бренда для подстановки в $brand$',
        metavar=''
    )

    parser.add_argument(
        '--new',
        type=float,
        help='сообщения с момента получения которых прошло меньше часов не будут обрабатываться. Только для чатов авито',
        metavar=''
    )

    parser.add_argument(
        '--old',
        type=float,
        help='сообщения с момента получения которых прошло больше часов не будут обрабатываться. Только для чатов авито',
        metavar=''
    )

    parser.add_argument(
        '--skipcanceled',
        action='store_true',
        help='не отвечать на отмененные отзывы из озона'
    )

    parser.add_argument(
        '--skipnormal',
        action='store_true',
        help='не отвечать на не отмененные отзывы из озона'
    )

    parser.add_argument(
        '--skipempty',
        action='store_true',
        help='не отвечать на пустые отзывы'
    )

    parser.add_argument(
        '--skipnotempty',
        action='store_true',
        help='не отвечать на не пустые отзывы'
    )

    parser.add_argument(
        '--days',
        type=int,
        help='глубина архива wildberries в днях. 0 — не обходить архив, только новые отзывы. По умолчанию 30',
        default=30,
        metavar=''
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='более подробное логирование'
    )

    parser.add_argument(
        '--ozonrequestmethod',
        choices=['browser', 'requests'],
        default='requests',
        help='method to use for Ozon API requests (browser or requests)'
    )

    parser.add_argument(
        '--show_browser',
        action='store_true',
        help='показывать браузер при активно режиме --ozonrequestmethod browser'
    )

    parser.add_argument(
        '--browser_wait_seconds',
        type=int,
        default=5,
        help='время для ожидания запуска браузера. -1 для ожидания нажатия'
    )

    parser.add_argument(
        '--user_data_dir',
        type=str,
        default='./settings/user_data',
        help='время для ожидания запуска браузера. -1 для ожидания нажатия'
    )

    return parser.parse_args()
