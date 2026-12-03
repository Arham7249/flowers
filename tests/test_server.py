import threading
import unittest
import urllib.error
import urllib.request

from server import create_server


DEDICATION_TEXT = (
    "here is a little surprise for my sweet angel "
    "for all the busy schedule and hard work she puts"
)


class BouquetServerTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(("127.0.0.1", 0))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_root_serves_dedication_page_with_reveal_link(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as response:
            self.assertEqual(response.status, 200)
            self.assertIn("text/html", response.headers.get("Content-Type", ""))
            body = response.read().decode("utf-8")

        self.assertIn(DEDICATION_TEXT, body)
        self.assertIn('href="lily.html"', body)
        self.assertNotIn('<canvas id="gl"></canvas>', body)

    def test_flowers_page_serves_bouquet_controls(self):
        for path in ("/flowers", "/lily.html"):
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as response:
                self.assertEqual(response.status, 200)
                self.assertIn("text/html", response.headers.get("Content-Type", ""))
                body = response.read().decode("utf-8")

            self.assertIn('<canvas id="gl"></canvas>', body)
            self.assertIn("pointermove", body)
            self.assertIn("keydown", body)

    def test_unknown_path_returns_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"http://127.0.0.1:{self.port}/missing")
        self.assertEqual(ctx.exception.code, 404)
        ctx.exception.close()


if __name__ == "__main__":
    unittest.main()
