import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import feedwire  # noqa: E402


class ParseFeedEncodingTest(unittest.TestCase):
    def test_unknown_encoding_is_value_error(self):
        data = (
            b'<?xml version="1.0" encoding="x-bogus-9"?>'
            b"<rss><channel><item><title>a</title></item></channel></rss>"
        )
        with self.assertRaises(ValueError):
            feedwire.parse_feed(data)


if __name__ == "__main__":
    unittest.main()
