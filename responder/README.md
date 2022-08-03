# responder

a tool for automating answering comments on marketplaces.

## supported marketplaces

* wildberries
* ozon

## usage

```
usage: main.py [-h] (--minutes  | --hours ) (--firefox | --chrome) (--wildberries | --ozon) [--longsleep] [--port]
```

## structure

```
|-src
|-main.py
|-settings
  |
  settings.json
  profile
  chromeprofile
```

profile is a firefox profile used by tool (you can log to sites in it. But tool will also save cookies into provided path)

chromeprofile is a chrome prifile.

chrome is used in debug mode to bypass cloudflare protecton so you should start  up it like this: `chrome.exe --remote-debugging-port=9222 --user-data-dir="path\chromeprofile"`

## settings example

```
{
    "wildberries": {
        "answers": "path/wbanswers.json",
        "cookies": "path\\wbcookies.pkl",
        "url": "https://seller.wildberries.ru/feedback-question/feedbacks/not-answered-feedbacks"
    },
    "ozon": {
        "answers": "path/ozanswers.json",
        "cookies": "path\\ozcookies.pkl",
        "url": "https://seller.ozon.ru/app/reviews?filter=NOT_VIEWED"
    },
    "drivers":{
        "chrome":"path/chromedriver.exe",
        "firefox":"path/geckodriver.exe"
    }
}
```

## answer generating algorithm

Algorithm is a bunch of "if" statements.
![algorithm](images/graph.svg)

answer file should look like this. There should be keys "greetings", "gratitude",
"apologies", "main", "recommendations", "goodbye", "5", "4", "3", "2", "1", "0".
```
{
    "greetings": [greeting1, greeting2 ...],

    "gratitude": [gratitude1, gratitude2 ...] ...
}
```

## TODO

- [x] debugging port selection
- [x] different answer files for different marketplaces
- [x] get rid off magical numbers in code
- [x] place urls in settings
- [ ] comment class and comment iterator
- [ ] database for saving information

