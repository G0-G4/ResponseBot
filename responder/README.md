# responder

инструмент для автоматизации ответов на отзывы на маркетплейсах

## поддерживаемые маркетплейсы

* wildberries
* ozon

## использование

```
usage: main.py [-h] (--firefox | --chrome) (--wildberries | --ozon) [--longsleep] [--shortsleep] [--port]
               [--maxanswers]

Bot for automatic answering comments on e-shops

optional arguments:
  -h, --help           show this help message and exit
  --firefox, -f
  --chrome, -c         chrome is used in debug mode. Launch it first
  --wildberries, -wb
  --ozon, -oz
  --longsleep , -s     pause before processing one page. This pause is needed for loading the page.
  --shortsleep , -ss   pause between answers.
  --port , -p          chrome debugging port
  --maxanswers , -ma   maximum number of answers
```
* запустить хром в debug режиме `chrome.exe --remote-debugging-port=9222`, можно использовать файл startchrome.cmd
* перейти на страницу с отзывами маркетплейса
* запустить бота
* дождаться остановки или остановить принудительно комбинацией клавишь `ctrl+c`

## генерация ответов

бот составляет ответы на основе 

## настройка

## установка

## вопросы
#### почему бот вдруг перестал работать?
Скорее всего сайт маркетплейса немного поменял структура и бот не может найти необходимые элементы.