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
    previous = "v0.2.0-beta.12" if tag=="v0.2.0-beta.13" else tag
    release = github(REPO + "/releases/tags/" + previous)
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

    stop = Event()

    def prepare():
        return stage(base, root / "state", tag, print, stop)

    def launch():
        subprocess.run([str(exe), "--startup-check"], cwd=base, check=True, timeout=90)

    def reject():
        launch()
        raise RuntimeError("Simulated post-launch rejection")

    if previous!=tag:
        launch()
        prior_hash = hashlib.sha256(exe.read_bytes()).digest()
        upgrade = Path(prepare())
        changes = json.loads((upgrade/"changes.json").read_text())
        assert "WAS.exe" in changes
        print("Upgrade",previous,tag,len(changes),sum(f["packed"] for f in changes.values()))
        try:
            apply(base,upgrade,reject)
        except RuntimeError as exc:
            assert str(exc)=="Simulated post-launch rejection"
        else:
            raise AssertionError("Expected rejection")
        assert hashlib.sha256(exe.read_bytes()).digest()==prior_hash
        launch()
        print("Earlier executable restored and launched")
        apply(base,upgrade,launch)
        assert prepare()=="" and user.read_bytes()==b"keep"
        print("Public version transition verified")
        stamp = engine.stat().st_mtime_ns
    license_file.unlink()
    exe.write_bytes(b"damaged")
    folder = Path(prepare())
    changed = json.loads((folder / "changes.json").read_text())
    assert set(changed) == {"WAS.exe", "engine/OLLAMA_LICENSE.txt"}, sorted(changed)
    print("Compressed repair bytes", sum(entry["packed"] for entry in changed.values()))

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


def check_local_reviewer(root):
    import private_engine
    from weights import provision
    from monitor_check import CASES
    from live_log import Journal,read_events
    from session_review import review
    from translation import local_chat
    import translation
    from session_review import inspect

    base=root/"installed"
    runtime=private_engine.runtime=translation.runtime=private_engine.Runtime(base)
    runtime.models=root/"temporary-test-weights"
    model="qwen3:1.7b"
    provision(base,runtime.models,model,lambda *a:None,Event())
    log=Journal(root,"Part I","Detailed",True)
    for source,arabic,bad in CASES:
        log.event("translation","translated",source=source,arabic=arabic,kind="dialogue")
    log.finish()
    rows=[r for r in read_events(log.path) if r["channel"]=="translation"]
    assert len(rows)==len(CASES)
    try:
        count=review(log.path,model,lambda *a:None,Event())
        assert int(count)==len(rows) and not runtime.alive()
        starts=runtime.starts
        assert review(log.path,model,lambda *a:None,Event())==count
        assert runtime.starts==starts
        print("Local review checkpoint and shutdown verified")
    except ValueError:
        print("Structured review interrupted. Measuring invalid responses separately.")
    results=json.loads((log.path/"analysis.json").read_text(encoding="utf8"))
    counts=dict(tp=0,fp=0,tn=0,fn=0,invalid=0)
    try:
        for row,(_,_,bad) in zip(rows,CASES):
            try:
                issues=results[row["id"]] if row["id"] in results else inspect(row,model,local_chat)
            except ValueError:
                counts["invalid"]+=1
                continue
            hit=bool(issues)
            counts[("t" if bad==hit else "f")+("p" if hit else "n")]+=1
    finally:
        runtime.stop()
    print("Synthetic CPU reviewer",counts)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        check(Path(folder))
        check_local_reviewer(Path(folder))
