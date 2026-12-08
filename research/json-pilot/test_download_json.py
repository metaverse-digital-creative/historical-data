"""Synthetic offline tests; no provider request is made."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from download_json import capture, inspect_payload

class FakeResponse:
    status = 200
    headers = {"Content-Type": "application/json"}
    def __init__(self, data):
        self.data = data
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self, limit):
        return self.data[:limit]
    def geturl(self):
        return "https://example.invalid/synthetic"

class AcquisitionTests(unittest.TestCase):
    def test_preserves_original_bytes_and_hash(self):
        raw = b'[{"date":1514764800,"synthetic":true}]'
        source = {"id":"synthetic","url":"https://example.invalid/synthetic",
                  "kind":"stablecoin_history"}
        with tempfile.TemporaryDirectory() as directory:
            result = capture(source, Path(directory), lambda *a, **k: FakeResponse(raw))
            path = Path(directory) / source["id"] / result["artifact"]
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(result["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(result["shape_checked_rows"], 1)
            self.assertEqual(result["redistribution"], "unreviewed; local only")
            manifests = list(path.parent.glob("*.manifest.json"))
            self.assertEqual(len(manifests), 1)
            self.assertEqual(json.loads(manifests[0].read_text()), result)

    def test_rejects_invalid_shapes_and_json(self):
        for raw in (b"[]", b"{}", b"<html>", b'[{"wrong":1}]',
                    b'[{"date":1,"date":2}]', b'[{"date":NaN}]'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    inspect_payload(raw, "stablecoin_history")

    def test_bitstamp_shape(self):
        row = {"timestamp":"1","open":"10","high":"12","low":"9",
               "close":"11","volume":"3"}
        raw = json.dumps({"data":{"ohlc":[row]}}).encode()
        self.assertEqual(inspect_payload(raw, "bitstamp_ohlc"), 1)
        with self.assertRaises(ValueError):
            inspect_payload(b'{"data":{"ohlc":[{}]}}', "bitstamp_ohlc")

    def test_invalid_body_not_written(self):
        source = {"id":"synthetic","url":"https://example.invalid/synthetic",
                  "kind":"stablecoin_history"}
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                capture(source, Path(directory), lambda *a, **k: FakeResponse(b"[]"))
            self.assertEqual(list(Path(directory).iterdir()), [])

if __name__ == "__main__":
    unittest.main()
