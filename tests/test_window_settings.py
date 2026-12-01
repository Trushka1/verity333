import unittest

from window_settings import parse_window_size


class WindowSizeTests(unittest.TestCase):
    def test_valid_size(self):
        self.assertEqual(parse_window_size("600", " 650 ", (1000, 900)), (600, 650))

    def test_rejects_non_integer_dimension(self):
        with self.assertRaisesRegex(ValueError, "целыми"):
            parse_window_size("600", "650.5", (1000, 900))

    def test_rejects_size_outside_limits(self):
        for width, height in (("100", "600"), ("600", "300"), ("1024", "700")):
            with self.subTest(width=width, height=height):
                with self.assertRaisesRegex(ValueError, "Ширина"):
                    parse_window_size(width, height, (1000, 900))


if __name__ == "__main__":
    unittest.main()
