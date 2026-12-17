"""Exercise byte-range repair and rollback against an actual public portable release."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from threading import Event
import urllib.request
from zipfile import ZipFile

from bootstrap import github, REPO
from maintenance import apply, stage
from version import VERSION


def check(root):
    tag = "v" + VERSION
    release = github(REPO + "/releases/tags/" + tag)
    asset = next(a for a in release["assets"] if a["name"] == "WAS-Game-Translator-Portable.zip")
    archive = root / "portable.zip"
    urllib.request.urlretrieve(asset["browser_download_url"], archive)
    with archive.open("rb") as stream:
        assert asset["digest"] == "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest()
    base = root / "installed"
    with ZipFile(archive) as bundle:
        bundle.extractall(base)
    exe = base / "WAS.exe"
    license_file = base / "engine" / "OLLAMA_LICENSE.txt"
    engine = base / "engine" / "ollama.exe"
    stamp = engine.stat().st_mtime_ns
    user = root / "state" / "models" / "blobs" / "sentinel"
    user.parent.mkdir(parents=True)
    user.write_bytes(b"keep")
    assert license_file.is_file() and exe.is_file()
    license_file.unlink()
    exe.write_bytes(b"damaged")
    stop = Event()

    def prepare():
        return stage(base, root / "state", tag, print, stop)

    folder = Path(prepare())
    changed = json.loads((folder / "changes.json").read_text())
    assert set(changed) == {"WAS.exe", "engine/OLLAMA_LICENSE.txt"}, sorted(changed)
    print("Compressed repair bytes", sum(entry["packed"] for entry in changed.values()))

    def launch():
        subprocess.run([str(exe), "--startup-check"], cwd=base, check=True, timeout=90)

    def reject():
        launch()
        raise RuntimeError("Simulated post-launch rejection")

    try:
        apply(base, folder, reject)
    except RuntimeError as exc:
        assert str(exc) == "Simulated post-launch rejection"
    else:
        raise AssertionError("Rollback not attempted")
    assert exe.read_bytes() == b"damaged" and not license_file.exists()
    print("Rollback verified")
    apply(base, folder, launch)
    assert prepare() == ""
    assert user.read_bytes() == b"keep" and engine.stat().st_mtime_ns == stamp
    print("Public range repair, packaged restart and unchanged files verified", tag)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        check(Path(folder))
