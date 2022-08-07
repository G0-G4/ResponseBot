class Comment():
    def __init__(self, article, star, comment, date, name, shop, answer_func, *args, **kwargs):
        self.article = article
        self.star = star
        self.comment = comment
        self.answer = None
        self.date = date
        self.name = name
        self.shop = shop
        self.answer_func = answer_func
        self.func_args = args
        self.func_kwargs = kwargs

    def set_answer(self, answer):
        self.answer = answer    
    
    def commit(self):
        assert(self.answer != None)
        self.answer_func(self.answer, *self.func_args, **self.func_kwargs)