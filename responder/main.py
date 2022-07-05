from selenium import webdriver
from Bot import Bot
import time

url="https://seller.wildberries.ru/feedback-question/feedbacks/not-answered-feedbacks"
bot = Bot(url)
bot.authorize()
time.sleep(20)
bot.respond()