# responder

a tool for automating answering comments on marketplaces.

## supported marketplaces

* wildberries
* ozon

## usage

```
usage: main.py [-h] (--minutes  | --hours ) (--firefox | --chrome) (--wildberries | --ozon) [--longsleep]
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
    "answers": "path\\answers.json",
    "cookies": {
        "wildberries" : "path\\wbcookies.pkl",
        "ozon" : "path\\ozcookies.pkl"
    },
    "drivers": {
        "chrome": "path\\chromedriver.exe",
        "firefox": "path\\firefoxdriver.exe"
    }
}
```

## answer generating algorithm

Algorithm is a bunch "if" statements.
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

- [ ] debugging port selection
- [ ] different answer files for different marketplaces
- [ ] get rid off magical numbers in code
- [ ] place urls in settings
- [ ] comment class and comment iterator
- [ ] database for saving information

