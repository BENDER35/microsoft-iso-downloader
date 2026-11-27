"""Pruebas unitarias sin acceso a Internet."""

import hashlib
import importlib.util
import http.server
import io
import pathlib
import sys
import threading
import unittest
from contextlib import redirect_stdout
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mido", ROOT / "microsoft_iso_downloader.py")
mido = importlib.util.module_from_spec(spec)
sys.modules["mido"] = mido
spec.loader.exec_module(mido)


class CatalogTests(unittest.TestCase):
    def test_edition_keys_unique(self):
        keys = [e.key for e in mido.CONNECTOR_EDITIONS]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue(keys)

    def test_official_pages(self):
        for edition in mido.CONNECTOR_EDITIONS:
            self.assertTrue(edition.page.startswith("https://www.microsoft.com/"), edition.key)
            self.assertGreater(edition.edition_id, 0)
        for family in mido.EVAL_FAMILIES:
            self.assertTrue(family.page.startswith("https://www.microsoft.com/en-us/evalcenter/"), family.key)

    def test_translations_have_same_keys(self):
        base = set(mido.STRINGS["es"])
        for lang in ("en", "ast"):
            self.assertEqual(base, set(mido.STRINGS[lang]), lang)
        for lang, table in mido.STRINGS.items():
            for key in ("app", "menu_exit", "burn_ask", "error"):
                self.assertTrue(table[key].strip(), (lang, key))

    def test_human_size(self):
        self.assertEqual(mido.human_size(0), "0.0 B")
        self.assertEqual(mido.human_size(1024), "1.0 KiB")
        self.assertIn("GiB", mido.human_size(5 * 1024 ** 3))


class HashTests(unittest.TestCase):
    def test_verify_sha256(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "test.iso"
            path.write_bytes(b"contenido de prueba")
            expected = hashlib.sha256(b"contenido de prueba").hexdigest()
            self.assertTrue(mido.verify_sha256(path, expected))
            self.assertFalse(mido.verify_sha256(path, "0" * 64))

    def test_official_hashes_parser(self):
        html = """<html><p>Hash values for the ISO files for Each Language</p>
        <table><tr><th>Country Locale</th><th>Hash Code</th></tr>
        <tr><td>English 64-bit</td><td>AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA</td></tr>
        <tr><td>Spanish 64-bit</td><td>BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB</td></tr>
        </table></html>"""
        with mock.patch.object(mido, "fetch_text", return_value=html):
            hashes = mido.official_hashes("https://example.invalid")
        self.assertEqual(hashes["english"], "a" * 64)
        self.assertEqual(hashes["spanish"], "b" * 64)


class DownloadTests(unittest.TestCase):
    def test_download_and_resume(self):
        payload = bytes(range(256)) * 4096  # 1 MiB

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                range_header = self.headers.get("Range")
                if range_header:
                    start = int(range_header.split("=")[1].split("-")[0])
                    data = payload[start:]
                    self.send_response(206)
                    self.send_header("Content-Length", str(len(data)))
                else:
                    start = 0
                    data = payload
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.shutdown)
        self.addCleanup(server.server_close)
        url = "http://127.0.0.1:%d/test.iso" % server.server_port
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            dest = pathlib.Path(tmp) / "test.iso"
            dest.write_bytes(payload[:1024])  # descarga parcial previa
            out = io.StringIO()
            with redirect_stdout(out):
                mido.download_image(url, dest, expected_size=len(payload), quiet=False)
            self.assertEqual(dest.read_bytes(), payload)
        server.shutdown()


class CliTests(unittest.TestCase):
    def test_help_and_version(self):
        for argv in (["--help"], ["--version"]):
            with self.assertRaises(SystemExit) as cm:
                with redirect_stdout(io.StringIO()):
                    mido.main(argv)
            self.assertEqual(cm.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
