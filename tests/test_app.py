import unittest

from src.app import handle_request


class TestHttp(unittest.TestCase):
    def test_health(self):
        self.assertEqual(handle_request("/health"), (200, {"status": "ok"}))

    def test_add(self):
        status, body = handle_request("/add?a=2&b=3")
        self.assertEqual(status, 200)
        self.assertEqual(body["result"], 6)

    def test_bad_number(self):
        status, body = handle_request("/add?a=abc&b=3")
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main()
