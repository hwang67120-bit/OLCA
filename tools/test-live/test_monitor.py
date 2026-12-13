import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import monitor


class MonitorTest(unittest.TestCase):
    def test_private_feed(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), monitor.Handler) as server:
            server.feed = monitor.Feed()
            server.feed.push(dict(type="chunk", text="<script>"))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with self.assertRaises(urllib.error.HTTPError) as error:
                    client.open(base + "/events/0")
                self.assertEqual(error.exception.code, 403)
                for index, count in [(0, 1), (1, 0)]:
                    req = urllib.request.Request(base + f"/events/{index}",
                                                 headers={"Authorization": "Bearer " + server.feed.key})
                    with client.open(req) as resp:
                        self.assertEqual(resp.headers["Cache-Control"], "no-store")
                        self.assertEqual(len(json.load(resp)), count)
            finally:
                server.shutdown()
                thread.join()

    def test_process(self):
        feed = monitor.Feed()
        code = monitor.watch([sys.executable, "-c", """print('ignore'); print('@live {"type":"start"}')"""], feed)
        self.assertEqual(code, 0)
        self.assertEqual([item["type"] for item in feed.after(0)], ["start"])


if __name__ == "__main__":
    unittest.main()
