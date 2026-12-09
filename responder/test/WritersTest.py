import sys

sys.path.append('.')
import unittest
import os
from source.Writers import *
from source.Comment import Comment


class SqlliteWriterTest(unittest.TestCase):

    def test_write(self):
        name = 'test_db'
        expected = [1, 'article', 5, 1696193843, 'name', 'commment', 'answer', 'shop']
        comment = Comment('article',
                          5,
                          'commment',
                          'answer',
                          1696193843,
                          'name',
                          'shop', None, None, None)
        writer = SqliteWriter(name)
        with writer:
            writer.write(comment)
        conn = sqlite3.connect(name + '.db')
        cur = conn.cursor()
        rows = list(*cur.execute("SELECT * FROM comments").fetchall())
        conn.close()
        self.assertEqual(expected, rows)
        os.remove(name + '.db')


class CsvWriterTest(unittest.TestCase):

    def test_write_multiline(self):
        name = 'comments'
        expected = ['article', '5', '2023-10-01 23:57:23', 'name', 'commment comment multiline comment', 'answer',
                    'shop']
        comment = Comment('article',
                          5,
                          'commment\ncomment\nmultiline\ncomment',
                          'answer',
                          1696193843,
                          'name',
                          'shop', None, None, None)
        writer = CsvWriter(name)
        with writer:
            writer.write(comment)
        with open(name + '.csv', newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter='\t')
            rows = list(*reader)
        self.assertEqual(expected, rows)
        os.remove(name + '.csv')


if __name__ == '__main__':
    unittest.main()
