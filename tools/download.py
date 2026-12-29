"""Download and verify Gugong Four Seasons release assets. Python 3.11+, standard library only."""
import argparse
import errno
import hashlib
import http.client
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = Path(__file__).with_name("assets.json")
RELEASES = "https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/"
BLOCK = 1024 ** 2
GROUPS = ("project", "film", "silent", "covers", "originals", "audio", "lighting",
          "construction", "art", "tests", "frames")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def safe_path(parent, name):
    """Zip paths must be portable, relative, and stay inside a dedicated asset tree."""
    parts = PurePosixPath(name).parts
    require(parts and not PurePosixPath(name).is_absolute(), f"Absolute path: {name}")
    require(all(part not in ("", "..", ".", ".git") and not part.endswith((" ", "."))
                and not any(c in part for c in ("\\", ":", "\0")) for part in parts),
            f"Invalid path: {name}")
    result = parent.joinpath(*parts)
    require(result.resolve().is_relative_to(parent.resolve()), f"Outside project: {name}")
    point = parent
    for part in parts:
        point = point / part
        require(not point.is_symlink(), f"Symbolic link: {point}")
    return result


def load_catalog():
    book = json.loads(CATALOG.read_text(encoding="utf8"))
    require(book["version"] == 1, "Unexpected index format")
    require(re.fullmatch(r"v\d+\.\d+\.\d+", book["release"]), "Unexpected release tag")
    require(book["url"] == RELEASES + book["release"] + "/", "Unsupported download host")
    by_name = {}
    for asset in book["assets"]:
        name = asset["name"]
        require(re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,100}\.(?:mp4|zip)", name), "Invalid download name")
        require(asset["group"] in GROUPS and name not in by_name, name)
        require(asset["size"] > 0 and re.fullmatch("[0-9a-f]{64}", asset["sha256"]), name)
        require(asset["files"], name)
        for file, (size, sha) in asset["files"].items():
            require(size >= 0 and re.fullmatch("[0-9a-f]{64}", sha), file)
        by_name[name] = asset
    return book


def frame_range(value):
    try:
        first, sep, stop = value.partition(":")
        a, b = int(first), int(stop if sep else first)
        if 1 <= a <= b <= 6960:
            return a, b
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Use a frame number or FIRST:LAST within 1–6960")


def choose(book, args):
    selected = set(args.groups)
    if args.all or "all" in selected:
        selected = set(GROUPS)
    require(not (selected - set(GROUPS)), "Unknown group. Use --list to see the available groups.")
    if args.frames:
        selected.add("frames")
    if not selected:
        selected.add("project")
    if "project" in selected:
        selected.difference_update(("film", "silent"))
    for asset in book["assets"]:
        if asset["group"] not in selected:
            continue
        files = asset["files"]
        if asset["group"] == "frames" and args.frames:
            left, right = args.frames
            if asset["end"] < left or asset["start"] > right:
                continue
            files = {name: rec for name, rec in files.items() if left <= int(name[-9:-4]) <= right}
        if files:
            yield asset, files


def verify_archive(path, asset):
    require(path.is_file() and path.stat().st_size == asset["size"], f"Size mismatch: {path}")
    require(digest(path) == asset["sha256"], f"SHA-256 mismatch: {path}")


def quarantine(partial):
    # An interrupted transfer may reach the expected length with corrupted bytes.
    retained = partial.with_name(f"{partial.name}.{time.time_ns()}.corrupt")
    require(not retained.exists(), f"Retained file already exists: {retained}")
    partial.rename(retained)
    print(f"  Damaged partial download preserved at {retained}", flush=True)


def download(url, asset, directory, offline):
    """Reuse completed archives or continue an interrupted HTTP transfer when supported."""
    target = safe_path(directory, asset["name"])
    if target.exists() or offline:
        verify_archive(target, asset)
        return target, False
    directory.mkdir(parents=True, exist_ok=True)
    partial = safe_path(directory, asset["name"] + ".part")
    total = asset["size"]
    for attempt in range(5):
        start = partial.stat().st_size if partial.exists() else 0
        if start > total:
            quarantine(partial)
            start = 0
        headers = {"User-Agent": "Gugong-Four-Seasons/1", "Accept-Encoding": "identity"}
        if start:
            headers["Range"] = f"bytes={start}-"
        try:
            if start < total:
                request = urllib.request.Request(url + asset["name"], headers=headers)
                with urllib.request.urlopen(request, timeout=120) as response:
                    require(response.geturl().startswith("https://"), "HTTPS required")
                    if response.status == 206:
                        ran = response.headers.get("Content-Range", "")
                        require(ran.startswith(f"bytes {start}-") and ran.endswith(f"/{total}"),
                                f"Unsupported range: {ran}")
                    elif response.status == 200:
                        start = 0
                    else:
                        raise OSError(f"HTTP {response.status}")
                    wrote = start
                    next_log = time.monotonic() + 15
                    with partial.open("ab" if start else "wb") as out:
                        for block in iter(lambda: response.read(BLOCK), b""):
                            wrote += len(block)
                            require(wrote <= total, f"Oversized response: {asset['name']}")
                            out.write(block)
                            if time.monotonic() >= next_log:
                                print(f"  {100*wrote/total:.1f}% of {total/1e6:.1f} MB", flush=True)
                                next_log = time.monotonic() + 15
                if partial.stat().st_size != total:
                    raise OSError("Transfer interrupted")
            try:
                verify_archive(partial, asset)
            except ValueError:
                quarantine(partial)
                if attempt == 4:
                    raise
                continue
            require(not target.exists(), f"Archive appeared during transfer: {target}")
            partial.rename(target)
            return target, True
        except (OSError, http.client.HTTPException) as exc:
            if attempt == 4 or getattr(exc, "errno", None) == errno.ENOSPC:
                raise
            print(f"  {type(exc).__name__}, retrying...", flush=True)
            time.sleep(2 ** attempt)
    raise OSError(asset["name"])


def copy_one(stream, dest, info):
    """Verify a fresh file before installing it. Never replace an edited working file."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    checksum = hashlib.sha256()
    size = 0
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".tmp", delete=False) as out:
            temp = Path(out.name)
            for block in iter(lambda: stream.read(BLOCK), b""):
                checksum.update(block)
                size += len(block)
                require(size <= info[0], f"Unexpected size: {dest}")
                out.write(block)
        require([size, checksum.hexdigest()] == info, f"Integrity failure: {dest}")
        try:
            os.link(temp, dest)
        except FileExistsError:
            raise
        except OSError:
            # Some removable volumes do not support hard links.
            with temp.open("rb") as source, dest.open("xb") as output:
                shutil.copyfileobj(source, output, BLOCK)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def install(path, asset, pending):
    if asset["name"].endswith(".mp4"):
        require(len(pending) == 1, "Unexpected video manifest")
        dest, info = next(iter(pending.values()))
        with path.open("rb") as source:
            copy_one(source, dest, info)
        return
    with zipfile.ZipFile(path) as archive:
        require(len(archive.infolist()) == len(asset["files"]) and
                set(archive.namelist()) == set(asset["files"]), f"Unexpected ZIP entries: {path}")
        for name, (dest, info) in pending.items():
            spec = archive.getinfo(name)
            require(spec.file_size == info[0] and not stat.S_ISLNK(spec.external_attr >> 16), name)
            with archive.open(spec) as source:
                copy_one(source, dest, info)


def existing(dest, info):
    if not dest.exists():
        return False
    if not dest.is_file() or dest.stat().st_size != info[0] or digest(dest) != info[1]:
        raise FileExistsError(f"Local file differs, kept intact: {dest}. Use --dest for another copy.")
    return True


def run(args):
    book = load_catalog()
    if args.list:
        for name in GROUPS:
            items = [a for a in book["assets"] if a["group"] == name]
            print(f"{name:14} {len(items):2}  {sum(a['size'] for a in items)/1e6:10,.2f} MB")
        return
    root = args.dest.expanduser().resolve()
    cache = (args.cache or root / ".downloads").expanduser().resolve()
    groups = list(choose(book, args))
    maximum = sum(a["size"] for a, _ in groups)
    print(f"{len(groups)} assets, up to {maximum/1e9:.3f} GB, destination {root}", flush=True)
    count = 0
    for i, (asset, files) in enumerate(groups, 1):
        label = asset["name"]
        print(f"[{i}/{len(groups)}] {label}  {len(files)} file(s)", flush=True)
        if args.plan:
            continue
        pending = {}
        for name, info in files.items():
            rel = asset.get("prefix", "") + name
            require(rel.startswith(("work/", "outputs/", "originals/", "cover-study/")), rel)
            dest = safe_path(root, rel)
            if not existing(dest, info):
                if args.verify:
                    raise FileNotFoundError(f"Missing: {dest}")
                pending[name] = (dest, info)
        if pending:
            path, fetched = download(book["url"], asset, cache, args.offline)
            install(path, asset, pending)
            if fetched and not args.keep:
                path.unlink()
        count += len(files)
    if not args.plan:
        print(f"Verified {count:,} files for {book['release']}.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("groups", nargs="*", help="Group names, default project. Use --list to display.")
    cli.add_argument("--frames", type=frame_range, metavar="FIRST:LAST", help="Inclusive, e.g. 3162:3164")
    cli.add_argument("--all", action="store_true", help="Install the full production tree.")
    cli.add_argument("--dest", type=Path, default=ROOT, help="Output root, defaults to the checkout.")
    cli.add_argument("--cache", type=Path, help="Archive directory, defaults to DEST/.downloads")
    cli.add_argument("--keep", action="store_true", help="Keep newly downloaded archives.")
    cli.add_argument("--offline", action="store_true", help="Read from cache only.")
    cli.add_argument("--verify", action="store_true", help="Only check installed files.")
    cli.add_argument("--list", action="store_true", help="List sizes without downloading.")
    cli.add_argument("--plan", action="store_true", help="List selected archives without downloading.")
    args = cli.parse_args()
    try:
        run(args)
    except (ValueError, OSError, zipfile.BadZipFile, http.client.HTTPException) as exc:
        cli.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
