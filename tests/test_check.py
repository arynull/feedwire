import contextlib
import io
import os
import socket
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import feedwire  # noqa: E402


class Args:
    limit = None


class CheckTruncatedFeedTest(unittest.TestCase):
    def test_truncated_response_does_not_stop_check(self):
        server = socket.socket()
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]

        def serve():
            conn, _ = server.accept()
            conn.recv(4096)
            conn.sendall(
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Type: application/rss+xml\r\n"
                b"Content-Length: 1000\r\n\r\n"
                b"<rss><channel><item><title>cut"
            )
            conn.close()
            server.close()

        threading.Thread(target=serve, daemon=True).start()

        with tempfile.TemporaryDirectory() as tmp:
            good = os.path.join(tmp, "good.xml")
            with open(good, "w", encoding="utf-8") as fh:
                fh.write(
                    '<rss version="2.0"><channel><item><guid>g1</guid>'
                    "<title>GoodItem</title><link>http://x/1</link>"
                    "</item></channel></rss>"
                )
            conn = feedwire.connect(os.path.join(tmp, "test.db"))
            conn.execute(
                "INSERT INTO feeds (url, name) VALUES (?, 'bad')",
                (f"http://127.0.0.1:{port}/feed.xml",),
            )
            conn.execute(
                "INSERT INTO feeds (url, name) VALUES (?, 'good')",
                ("file://" + good,),
            )
            conn.commit()

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = feedwire.cmd_check(conn, Args())
            conn.close()

        self.assertEqual(rc, 0)
        self.assertIn("ERROR fetch failed", out.getvalue())
        self.assertIn("[NEW] good :: GoodItem :: http://x/1", out.getvalue())


if __name__ == "__main__":
    unittest.main()
