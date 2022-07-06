from classes.Bots.Bots import WbBot
from classes.Pages.Pages import WbPage
from classes.Pages.Constants import URL
import time


page = WbPage(URL)
bot = WbBot(page, "answers.json")
bot.process()