from source.Comments import Comment
import re

class Accepter:

    def __init__(self, star: int, stop_words: set):
        self.star = star
        self.stop_words = stop_words

    def accept(self, comment: Comment) -> bool:
        if comment.star >= self.star and not self.stop_word_in(comment.comment):
            return True
        return False
    
    def stop_word_in(self, comment: str) -> bool:
        comment = self.remove_punctuation(comment).lower()
        words = set(comment.split())
        return bool(words & self.stop_words)

    def remove_punctuation(self, text):
        return re.sub(r'[^\w\s]|_', '', text)