import sys
import unittest

sys.path.append('.')

from source.WinTest import run_win_test


class WinTestTest(unittest.TestCase):

    def test_win_test_passes(self):
        self.assertEqual(0, run_win_test())


if __name__ == '__main__':
    unittest.main()
