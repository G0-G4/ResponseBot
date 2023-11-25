import logging
from datetime import datetime

logger = logging.getLogger('source')

class Comment():
    def __init__(self, article, star, comment, answer, date, name, shop, answer_func, *args, **kwargs):
        self.article       = article
        self.star          = star
        self.comment       = comment
        self.answer        = answer
        self.date          = date
        self.name          = name
        self.shop          = shop
        self.__answer_func = answer_func
        self.__func_args   = args
        self.__func_kwargs = kwargs
    
    def commit(self, demo):
        assert(self.answer != None)
        logger.info('отзыв:\n' + str(self))
        self.__answer_func(self.answer, demo, *self.__func_args, **self.__func_kwargs)

    def __str__(self):
        return f'\
            article = {self.article}\n\
            star = {self.star}\n\
            comment = {self.comment}\n\
            answer = {self.answer}\n\
            date = {datetime.fromtimestamp(self.date)}\n\
            name = {self.name}\n\
            shop = {self.shop}'