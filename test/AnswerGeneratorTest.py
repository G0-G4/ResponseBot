import sys

from source.Comment import Comment
from source.answerGenerators import *
from source.answerGenerators.Constants import *

sys.path.append('.')
import unittest


class AnswerGeneratorTest(unittest.TestCase):

    def test_substitute_full(self):
        generator = AnswerGenerator({}, {BRAND: 'rogaicopita'})
        res = generator.substitute('vasya', 'hello $name$ from $brand$')
        self.assertEqual('hello vasya from rogaicopita', res)

    def test_check_answer_error(self):
        generator = AnswerGenerator({}, {BRAND: None})
        self.assertRaises(RuntimeError, generator.check_answer, 'hello from $name$')
        self.assertRaises(RuntimeError, generator.check_answer, 'hello from $brand$')

    def test_list_generator(self):
        generator = ListGenerator({"normal": {
            "5": [
                "answer for 5",
            ],
            "4": [
                "answer for 4",
            ],
            "empty" : {
                "5": ["answer for 5 empty"]
            }},
            "canceled": {
                "5": ["answer for 5 canceled"],
                "empty": {
                    "5": ['answer for 5 empty cancelled'],
                }},

        }, dict())
        comment = Comment(None, 4, 'comment', None, None, None, None, None, None, None)
        comment.status = 'normal'
        self.assertEqual('answer for 4', generator.generate_answer(comment))
        comment.star = 5
        self.assertEqual('answer for 5', generator.generate_answer(comment))
        comment.status = 'canceled'
        self.assertEqual('answer for 5 canceled', generator.generate_answer(comment))
        comment.comment = ''
        self.assertEqual('answer for 5 empty cancelled', generator.generate_answer(comment))
        comment.comment = '\t'
        self.assertEqual('answer for 5 empty cancelled', generator.generate_answer(comment))
        comment.comment = '\n'
        self.assertEqual('answer for 5 empty cancelled', generator.generate_answer(comment))
        comment.comment = '   '
        self.assertEqual('answer for 5 empty cancelled', generator.generate_answer(comment))
        comment.status = 'normal'
        self.assertEqual('answer for 5 empty', generator.generate_answer(comment))

    def test_regenerates_until_name_placeholder_is_gone(self):
        generator = AnswerGenerator({}, {})
        answers = iter(['привет $name$', 'привет'])
        generator.get_answer = lambda comment: next(answers)
        comment = Comment(None, 5, 'текст', None, 0, None, 'wb', None, 'normal', '1')
        self.assertEqual('привет', generator.generate_answer(comment))


if __name__ == '__main__':
    unittest.main()

