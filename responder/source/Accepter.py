from source.Comments import Comment
import re

class Accepter:

    def __init__(self, star: int, stop_words: set, skip_canceled: bool = False):
        self.star = star
        self.stop_words = stop_words
        self.skip_canceled = skip_canceled

    def accept(self, comment: Comment) -> bool:
        if self.skip_canceled and comment.status == 'canceled':
            return False
        if comment.star < self.star or self.stop_word_in(comment.comment):
            return False
        return True
    
    def stop_word_in(self, comment: str) -> bool:
        comment = self.remove_punctuation(comment).lower()
        words = set(comment.split())
        return bool(words & self.stop_words)

    def remove_punctuation(self, text):
        return re.sub(r'[^\w\s]|_', '', text)