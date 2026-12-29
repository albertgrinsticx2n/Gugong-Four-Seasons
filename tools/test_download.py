"""Local tests. Run python tools/test_download.py from a clean checkout. No network needed."""
import argparse
import contextlib
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import download as dl


def checksum(data):
    return hashlib.sha256(data).hexdigest()


class Response(io.BytesIO):
    def __init__(self, content, status=200, header=""):
        super().__init__(content)
        self.status = status
        self.headers = {"Content-Range": header}

    def geturl(self):
        return "https://example.invalid/archive.zip"


class DownloadTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.dest = self.root / "working directory"
        self.partial = self.root / "archive.zip.part"
        self.body = b"small local example"
        self.name = "outputs/场景/镜头.txt"
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as z:
            z.writestr(self.name, self.body)
        self.blob = data.getvalue()
        self.asset = {"name": "archive.zip", "size": len(self.blob),
                      "sha256": checksum(self.blob),
                      "files": {self.name: [len(self.body), checksum(self.body)]}}

    def test_catalog(self):
        book = dl.load_catalog()
        args = argparse.Namespace(groups=[], all=True, frames=None)
        groups = list(dl.choose(book, args))
        paths = [asset.get("prefix", "") + p for asset, files in groups for p in files]
        self.assertEqual(len(set(paths)), len(paths))
        self.assertEqual(len(paths), 7861)
        self.assertEqual(sum(p.endswith(".blend") for p in paths), 53)
        self.assertEqual(sorted(p for p in paths if p.startswith("work/footage/raw/")),
                         [f"work/footage/raw/g_{n:05d}.png" for n in range(1, 6961)])
        manifest = (dl.ROOT / "SHA256SUMS.txt").read_text(encoding="utf8")
        self.assertEqual({n: h for h, n in (line.split() for line in manifest.splitlines())},
                         {a["name"]: a["sha256"] for a in book["assets"]})

    def test_frame_boundaries(self):
        args = argparse.Namespace(groups=[], all=False, frames=dl.frame_range("120:121"))
        batches = list(dl.choose(dl.load_catalog(), args))
        self.assertEqual([list(files) for _, files in batches],
                         [["work/footage/raw/g_00120.png"], ["work/footage/raw/g_00121.png"]])
        for bad in ("0", "-1", "6961", "2:1", "abc"):
            with self.assertRaises(argparse.ArgumentTypeError):
                dl.frame_range(bad)

    def test_cannot_escape(self):
        for path in ("../file", "/absolute", "work/../.git/config", "C:/external",
                     "work/..\\file", "work/bad."):
            with self.assertRaises(ValueError):
                dl.safe_path(self.dest, path)

    def test_offline_and_existing_edits(self):
        path = self.root / self.asset["name"]
        path.write_bytes(self.blob)
        with patch.object(dl.urllib.request, "urlopen", side_effect=AssertionError):
            self.assertEqual(dl.download("", self.asset, self.root, True), (path, False))
        dest = dl.safe_path(self.dest, self.name)
        info = self.asset["files"][self.name]
        pending = {self.name: (dest, info)}
        dl.install(path, self.asset, pending)
        self.assertTrue(dl.existing(dest, info))
        dest.write_bytes(b"an edit")
        with self.assertRaises(FileExistsError):
            dl.existing(dest, info)
        with self.assertRaises(FileExistsError):
            dl.install(path, self.asset, pending)
        self.assertEqual(dest.read_bytes(), b"an edit")

    def test_bad_inner_hash(self):
        dest = dl.safe_path(self.dest, self.name)
        with self.assertRaises(ValueError):
            dl.copy_one(io.BytesIO(b"wrong"), dest, self.asset["files"][self.name])
        self.assertFalse(dest.exists())
        self.assertFalse(list(dest.parent.glob("*.tmp")))

    def fetch(self, response):
        with patch.object(dl.urllib.request, "urlopen", return_value=response) as fetch:
            with contextlib.redirect_stdout(io.StringIO()):
                path, fresh = dl.download("https://example.invalid/", self.asset, self.root, False)
            self.assertTrue(fresh)
            self.assertEqual(path.read_bytes(), self.blob)
            self.assertFalse(self.partial.exists())
            return fetch.call_args.args[0]

    def test_resumed_range(self):
        self.partial.write_bytes(self.blob[:11])
        n = len(self.blob)
        request = self.fetch(Response(self.blob[11:], 206, f"bytes 11-{n-1}/{n}"))
        self.assertEqual(request.get_header("Range"), "bytes=11-")

    def test_server_ignores_range(self):
        self.partial.write_bytes(self.blob[:18])
        self.fetch(Response(self.blob))

    def test_corrupt_partial(self):
        bad = b"x" * len(self.blob)
        self.partial.write_bytes(bad)
        self.fetch(Response(self.blob))
        self.assertEqual([p.read_bytes() for p in self.root.glob("*.corrupt")], [bad])


if __name__ == "__main__":
    unittest.main()
