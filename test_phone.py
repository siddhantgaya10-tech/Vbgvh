import unittest
import urllib.error
import urllib.request

import phone


class PhoneTest(unittest.TestCase):
    def test_token_required(self):
        server, url = phone.start(":memory:", port=0)
        base = f"http://127.0.0.1:{server.server_port}/"
        try:
            self.assertIn(b"ITACHI", urllib.request.urlopen(base + url.rsplit("/", 1)[1]).read())
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(base + "wrong")
        finally:
            server.shutdown()
            server.server_close()
