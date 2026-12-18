"""Back up Hakluyt to a private Backblaze B2 bucket with restic."""

import getpass
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import warnings
from contextlib import closing


ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path.home() / ".config/hakluyt/backup.json"
TREES = ("sources", "data")
CATALOGUE = "data/hakluyt.sqlite"
ENDPOINT = re.compile(r"s3\.([a-z0-9-]+)\.backblazeb2\.com")


def configure(bucket):
    """Read secrets only from a private terminal, never command arguments."""
    if not sys.stdin.isatty():
        sys.exit("Run configure in your own terminal.")
    if CONFIG.exists():
        sys.exit(f"Already configured at {CONFIG}. Keep the existing restic password.")
    if not re.fullmatch(r"[a-z0-9-]{6,50}", bucket):
        sys.exit("Supply the B2 bucket name in lowercase.")
    warnings.simplefilter("error", getpass.GetPassWarning)
    endpoint = input("B2 S3 endpoint (Buckets → Endpoint): ").strip().lower()
    endpoint = endpoint.removeprefix("https://").rstrip("/")
    if not ENDPOINT.fullmatch(endpoint):
        sys.exit("Expected a Backblaze endpoint such as s3.us-west-004.backblazeb2.com")
    key_id = getpass.getpass("B2 keyID (hidden): ").strip()
    key = getpass.getpass("B2 applicationKey (hidden): ").strip()
    if not key_id or not key:
        sys.exit("Both B2 key values are required.")
    print("Keep the restic password in a password manager. It is required for recovery.")
    password = getpass.getpass("Restic repository password (hidden): ")
    if not password.strip() or password != getpass.getpass("Repeat restic password: "):
        sys.exit("Password empty or mismatched. Nothing saved.")
    CONFIG.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with CONFIG.open("x", encoding="utf-8") as out:
        json.dump(dict(bucket=bucket, endpoint=endpoint, key_id=key_id,
                       key=key, password=password), out)
    print(f"Saved private settings to {CONFIG}. No data uploaded.")


def settings():
    if not CONFIG.is_file():
        sys.exit("Run scripts/backup.py configure BUCKET first.")
    if CONFIG.stat().st_mode & 0o077:
        sys.exit(f"Restrict {CONFIG} to its owner (chmod 600).")
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    endpoint = ENDPOINT.fullmatch(config["endpoint"])
    if not endpoint:
        sys.exit("Expected a Backblaze B2 endpoint.")
    return {
        "HOME": str(Path.home()),
        "RESTIC_REPOSITORY": f"s3:https://{config['endpoint']}/{config['bucket']}/hakluyt",
        "RESTIC_PASSWORD": config["password"],
        "AWS_DEFAULT_REGION": endpoint[1],
        "AWS_ACCESS_KEY_ID": config["key_id"],
        "AWS_SECRET_ACCESS_KEY": config["key"],
    }


def restic(env, *args, cwd=None):
    binary = shutil.which("restic")
    if not binary:
        sys.exit("Install restic first.")
    result = subprocess.run([binary, *args], env=env, cwd=cwd)
    if result.returncode:
        sys.exit(result.returncode)


def inventory():
    """Detect changes during staging, including imports that finish mid-copy."""
    files = {}
    for tree in TREES:
        for path in (ROOT / tree).rglob("*"):
            if path.name.endswith(".lock"):
                sys.exit(f"Found {path.relative_to(ROOT)}. Retry after the writer finishes.")
            info = path.lstat()
            files[path] = (info.st_ino, info.st_size, info.st_mtime_ns)
    return files


def stage_files(stage):
    before = inventory()
    databases = [p for p in before if p.suffix == ".sqlite" and not p.is_symlink() and p.is_file()]
    catalogue = ROOT / CATALOGUE
    if catalogue not in databases:
        sys.exit(f"Missing catalogue file {CATALOGUE}.")

    # Preserve the exact bytes of static inputs referenced by checksums.
    # Let SQLite include committed changes for live databases and omit their journals.
    skip = set()
    for path in databases:
        journals = {path.with_name(path.name + suffix) for suffix in ("-wal", "-shm", "-journal")}
        if path == catalogue or not journals.isdisjoint(before):
            skip.add(path)
            skip.update(journals)

    def ignore(directory, names):
        return [name for name in names if Path(directory) / name in skip]

    for tree in TREES:
        shutil.copytree(ROOT / tree, stage / tree, symlinks=True, ignore=ignore)
    for path in databases:
        dest = stage / path.relative_to(ROOT)
        if path in skip:
            with (
                closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as live,
                closing(sqlite3.connect(dest)) as copy,
            ):
                live.backup(copy)
        with closing(sqlite3.connect(dest.as_uri() + "?mode=ro&immutable=1", uri=True)) as checked:
            if checked.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                sys.exit(f"Integrity check failed for {path.relative_to(ROOT)}.")
            if path == catalogue:
                count = checked.execute("SELECT count(*) FROM voyages").fetchone()[0]
    if before != inventory():
        sys.exit("Files in sources/ or data/ changed during staging. Retry the backup.")
    return count


def backup(env):
    with tempfile.TemporaryDirectory(prefix="hakluyt-") as directory:
        stage = Path(directory)
        count = stage_files(stage)
        print(f"Staged {count} voyages in {CATALOGUE}.", flush=True)
        # Temporary absolute paths change on each run. Group by host and tag.
        restic(env, "backup", "--group-by", "host,tags", "--tag", "hakluyt", *TREES, cwd=stage)


if __name__ == "__main__":
    os.umask(0o077)
    if len(sys.argv) == 3 and sys.argv[1] == "configure":
        configure(sys.argv[2])
    elif sys.argv[1:] == ["backup"]:
        backup(settings())
    elif len(sys.argv) == 4 and sys.argv[1] == "cat":
        # Restic uses dump for file contents and cat for internal objects.
        restic(settings(), "dump", "--", sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 2 and sys.argv[1] in ("init", "snapshots", "ls", "check", "restore"):
        restic(settings(), *sys.argv[1:])
    else:
        sys.exit("Usage: python3 scripts/backup.py configure BUCKET | init | backup | "
                 "snapshots | ls SNAPSHOT [DIR ...] | cat SNAPSHOT FILE | check | restore ...")
