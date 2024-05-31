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

    writer_select = parser.add_mutually_exclusive_group()
    writer_select.add_argument(
        "--probabilistic",
        action='store_const',
        help='составление отзыва из частей.',
        const='probabilistic',
        dest='generator'
    )
    writer_select.add_argument(
        "--fromlist",
        action='store_const',
        help='выбирает отзывы из списка.',
        const='list',
        dest='generator'
    )

    parser.add_argument(
        "--file",
        type=str,
        help='файл для генерации ответов'
    )

    parser.add_argument(
        '--shortsleep', '-ss',
        default = 0.5,
        metavar = '',
        type = float,
        help = 'пауза между ответами.')

    parser.add_argument(
        '--maxanswers', '-ma',
        type = float,
        help = 'максимальное количество ответов',
        default = float('inf'),
        metavar = ''
    )

    parser.add_argument(
        '--fromstar', '-fs',
        type = int,
        help = 'оценка с которой начинать обработку.',
        default=0,
        metavar=''
    )

    parser.add_argument(
        '--answers',
        action='store_true',
        help = 'вывести примеры ответов.',
    )

    parser.add_argument(
        '--version',
        action='store_true',
        help = 'показать текущую версию',
    )

    parser.add_argument(
        '--timeleft',
        action='store_true',
        help = 'вывести оставшееся время лицензии в днях'
    )

    parser.add_argument(
        '--api',
        action='store_true',
        help = 'использовать api для ответов.',
    )

    parser.add_argument(
        '--companyid',
        type = str,
        help = 'id компании ozon',
        metavar = ''
    )

    parser.add_argument(
        '--cookies',
        type = str,
        help = 'путь до cookies',
        metavar = ''
    )

    parser.add_argument(
        '--apikey',
        type = str,
        help = 'api токен',
        metavar = ''
    )

    parser.add_argument(
        '--everyminutes',
        type = float,
        help = 'пауза между запусками в минутах',
        metavar = ''
    )

    parser.add_argument(
        '--brand',
        type = str,
        help = 'название бренда для подстановки в $brand$',
        metavar = ''
    )

    parser.add_argument(
        '--new',
        type = float,
        help = 'сообщения с момента получения которых прошло меньше часов не будут обрабатываться. Только для чатов авито',
        metavar = ''
    )

    parser.add_argument(
        '--old',
        type = float,
        help = 'сообщения с момента получения которых прошло больше часов не будут обрабатываться. Только для чатов авито',
        metavar = ''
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

    return parser.parse_args()
