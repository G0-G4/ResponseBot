import sys

sys.path.append('.')
import unittest
from source.Accepter import Accepter
from source.Comment import Comment


class AccepterTest(unittest.TestCase):

    def test_remove_punctuation(self):
        accepter = Accepter(0, set())
        res = accepter.remove_punctuation('раз! два, три?!"№;%:?*()__+-=~`\'"{}[]$')
        self.assertEqual(res, 'раз два три')

    def test_stop_word_in(self):
        s = set(['раз', 'два', 'три'])
        accepter = Accepter(0, s)
        res = accepter.stop_word_in('привет,  Раз! привет')
        self.assertTrue(res)

    def test_accept_star(self):
        comment = Comment(None, 5, '', None, None, None, None, None, None, None)
        accepter = Accepter(4, set())
        self.assertTrue(accepter.accept(comment))
        comment.star = 4
        self.assertTrue(accepter.accept(comment))
        comment.star = 3
        self.assertFalse(accepter.accept(comment))

    def test_accept_word(self):
        comment = Comment(None, 5, 'два', None, None, None, None, None, None, None)
        s = set(['раз', 'два', 'три'])
        accepter = Accepter(0, s)
        self.assertFalse(accepter.accept(comment))
        comment.comment = 'привет мир!'
        self.assertTrue(accepter.accept(comment))

    def test_accept_both(self):
        comment = Comment(None, 2, '', None, None, None, None, None, None, None)
        s = set(['раз', 'два', 'три'])
        accepter = Accepter(4, s)
        self.assertFalse(accepter.accept(comment))
        comment.comment = 'привет мир три!'
        comment.star = 5
        self.assertFalse(accepter.accept(comment))

    def test_skip_canceled(self):
        comment = Comment(None, 2, '', None, None, None, None, None, None, None)
        comment.status = 'canceled'
        accepter = Accepter(0, set(), True)
        self.assertFalse(accepter.accept(comment))
        comment.comment = 'привет мир три!'
        comment.status = 'normal'
        self.assertTrue(accepter.accept(comment))

    def test_skip_normal(self):
        comment = Comment(None, 2, '', None, None, None, None, None, None, None)
        comment.status = 'canceled'
        accepter = Accepter(0, set(), False, True)
        self.assertTrue(accepter.accept(comment))
        comment.comment = 'привет мир три!'
        comment.status = 'normal'
        self.assertFalse(accepter.accept(comment))

    def test_skip_empty(self):
        comment = Comment(None, 2, 'комментарий', None, None, None, None, None, None, None)
        accepter = Accepter(0, set(), skip_empty=True)
        self.assertTrue(accepter.accept(comment))
        comment.comment = ''
        self.assertFalse(accepter.accept(comment))
        comment.comment = '  '
        self.assertFalse(accepter.accept(comment))
        comment.comment = '\t'
        self.assertFalse(accepter.accept(comment))
        comment.comment = '\n'
        self.assertFalse(accepter.accept(comment))

    def test_skip_not_empty(self):
        comment = Comment(None, 2, '', None, None, None, None, None, None, None)
        accepter = Accepter(0, set(), skip_not_empty=True)
        self.assertTrue(accepter.accept(comment))
        comment.comment = '  '
        self.assertTrue(accepter.accept(comment))
        comment.comment = '\n'
        self.assertTrue(accepter.accept(comment))
        comment.comment = '\t'
        self.assertTrue(accepter.accept(comment))
        comment.comment = 'комментарий'
        self.assertFalse(accepter.accept(comment))


if __name__ == '__main__':
    unittest.main()
