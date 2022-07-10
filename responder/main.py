from classes.Bots.Bots import WbBot
from classes.Pages.Pages import WbPage
from classes.Pages.Constants import URL
import PySimpleGUI as sg
import threading
import json
from os.path import exists



sg.theme('TealMono')

SETTINGS = r'settings\settings.json'
NAME = 'wbResponder'

with open (SETTINGS, 'r', encoding='utf-8') as f:
    settings = json.load(f)

def update_setting(key, value):
    global settings
    settings[key] = value
    with open (SETTINGS, 'w', encoding='utf-8') as f:
        json.dump(settings, f)

layout = [

    [sg.Text('Browser:'), sg.Combo(['Firefox', 'Chrome'],
        key='-BROWSER-',
        default_value=settings['browser'],
        enable_events=True)],

    [sg.Input(settings['driver'],
        key='-DRIVER_INPUT-',
        disabled=True, enable_events=True),
        sg.FileBrowse(key='-DRIVER_BROWSE-',
            target='-DRIVER_INPUT-',
            file_types=(("Binary Files", "*.exe"),))],

    [sg.Input(settings['answers'],
        key='-ANSWERS_INPUT-',
        disabled=True, enable_events=True),
        sg.FileBrowse(key='-ANSWERS_BROWSE-',
            target='-ANSWERS_INPUT-',
            file_types=(("Text Files", "*.json"),))],

    [sg.Button('Run'), sg.Button('Cancel')],

    [sg.Text('', key = 'INFO')]
    ]

window = sg.Window(
    NAME,
    layout,
    # size=(300, 100),
    # resizable=True,
    finalize=True,
    element_justification='c',
    icon = r'images\icon.ico')

window['Cancel'].update(disabled = True)
page = bot = None

while True:
    event, values = window.read()
    if event == sg.WIN_CLOSED:
        break
    elif event == 'Run':
        # если нет куки авторизовать и сохранить
        # print(settings)
        if not page and not bot:
            page = WbPage(URL, settings['driver'], settings['browser'])
            bot = WbBot(page, settings['answers'])
            if not exists(settings['cookies']):
                page.log_in(settings['cookies'])
                sg.popup('click after logging in')
            bot.authorize(settings['cookies'])
        ev = threading.Event()
        th = threading.Thread(
            target=bot.process,
            args = (window, ev, '-THREAD-'),
            daemon = True)
        th.start()
        window['Run'].update(disabled=True)
        window['Cancel'].update(disabled = False)
    elif event == '-THREAD-':
        ...
    elif event == 'Cancel':
        ev.set()
        window['Run'].update(disabled=False)
        window['Cancel'].update(disabled = True)
        print('cancel')
        # page.close()
    elif event == 'choose':
        print('choose')
        file = sg.popup_get_file('',
            no_window=True,
            file_types=(("Text Files", "*.json"),))
        if file:
            update_setting('answers', file)
        window['INFO'].update('')
        print(file)

    elif event == '-DRIVER_INPUT-':
        update_setting('driver', values['-DRIVER_INPUT-'])
    
    elif event == '-ANSWERS_INPUT-':
        update_setting('answers', values['-ANSWERS_INPUT-'])

    elif event == '-BROWSER-':
        update_setting('browser', values['-BROWSER-'])

    elif event == 'about':
        print('popup')
        sg.Popup(f'\n{NAME}\nversion 0.0\ncreated by G0-G4', )

window.close()