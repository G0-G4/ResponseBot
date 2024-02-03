import sys
sys.path.append('.')
import unittest
from source.AnswerGenerator import *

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
        generator = ListGenerator({'answers': ['answer', '$name$', '$brand$', '$brand$, $name$']}, dict())
        self.assertEqual(['answer', '$brand$'],generator.answers)


if __name__ == '__main__':
    unittest.main()