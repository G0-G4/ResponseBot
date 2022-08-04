class Comment():
    def __init__(self, article, star, comment, date, name, answer_func, *args, **kwargs):
        self.article = article
        self.star = star
        self.comment = comment
        self.date = date
        self.name = name
        self.answer_func = answer_func
        self.func_args = args
        self.func_kwargs = kwargs
    
    def answer(self, answer):
        self.answer_func(answer, *self.func_args, **self.func_kwargs)