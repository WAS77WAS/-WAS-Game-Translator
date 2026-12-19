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
    previous = "v0.2.0-beta.14" if tag=="v0.2.0-beta.15" else tag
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
    try:
        review_scenes()
    finally:
        runtime.stop()

def review_scenes():
    """Only scripted, original pairs. No player input or answers supplied."""
    import time
    from profiles import PROFILES
    from translation import Translator
    scenes=[
        ("Ellie: I thought the stairs would hold.","Joel: So did I."),
        ("Joel: Did you warn her?","Ellie: I tried, but she wouldn't listen."),
        ("Ellie: The truck won't start.","Joel: Just what we needed."),
        ("Joel: I can barely hear you.","Ellie: I'm trying not to shake."),
        ("Dina: Did you leave the map behind?","Ellie: I wish I hadn't."),
        ("Ellie: I never told him where you were.","Dina: Then how did he find me?"),
        ("Dina: I can cover the door.","Ellie: Don't stick your neck out for me."),
        ("Ellie: You got back before dark.","Dina: Only by the skin of my teeth."),
        ("Dina: Keep an eye on the gate.","Ellie: I never took my eyes off it."),
        ("Ellie: That was supposed to be a secret.","Dina: I hardly said a word."),
        ("Dina: We are not out of the woods yet.","Ellie: I know. I can still hear them."),
        ("Ellie: I was afraid you might be hurt.","Dina: Just a scratch, I promise.")]
    for i,lines in enumerate(scenes):
        profile=list(PROFILES.values())[min(1,i//4)]
        translator=Translator(profile["dictionary"],cpu=True,hints=profile["context"])
        for line in lines:
            start=time.monotonic()
            result=translator.translate(line)
            print("SCENE14",json.dumps([i,line,result,translator.route,round((time.monotonic()-start)*1000)]))




def compare_reviewers(model):
    from monitor_check import CASES
    from session_review import inspect
    from translation import local_chat
    from quality import signals
    import time

    fresh=[
        ("The lamp went out.","أضاء المصباح.",True),
        ("He came back alone.","عاد وحده.",False),
        ("She took my coat.","أخذت معطفها.",True),
        ("He left before sunrise.","غادر قبل الشروق.",False),
        ("You saved me.","أنقذتك.",True),
        ("We barely escaped.","نجونا بأعجوبة.",False),
        ("I didn't see her.","رأيتها.",True),
        ("He's pulling your leg.","إنه يمازحك.",False),
        ("There are six of them.","عددهم سبعة.",True),
        ("I'm all ears.","كلي آذان صاغية.",False),
        ("She'll meet us by the river.","قابلتنا بجانب النهر.",True),
        ("The radio is dead.","تعطل المذياع.",False),
        ("The floor is wet.","الأرض مبتلة بالدماء.",True),
        ("We have no time.","لم يعد لدينا وقت.",False),
        ("We need both keys.","نحتاج إلى مفتاح واحد.",True),
        ("Nobody got hurt.","لم يصب أحد بأذى.",False),
        ("Stay out of sight.","قف أمام الجميع.",True),
        ("What a relief!","يا للراحة!",False),
        ("She was worried sick.","كانت سعيدة للغاية.",True),
        ("It slipped my mind.","غاب الأمر عن بالي.",False)]
    for group,examples in (("original",CASES),("fresh",fresh)):
        counts={k:dict(tp=0,fp=0,tn=0,fn=0,invalid=0) for k in ("rules","model","union")}
        start=time.monotonic()
        for source,arabic,bad in examples:
            flag=bool(signals(source,arabic))
            try:
                hit=bool(inspect(dict(source=source,arabic=arabic,kind="dialogue"),model,local_chat))
            except ValueError:
                hit=None
            print(group,source,"expected",bad,"rules",flag,"model",hit)
            for method,pred in (("rules",flag),("model",hit),("union",flag or hit)):
                key="invalid" if pred is None else ("t" if pred==bad else "f")+("p" if pred else "n")
                counts[method][key]+=1
        for method,stats in counts.items():
            print("RESULT",model,group,method,stats)
        print("SECONDS",group,round(time.monotonic()-start,2))


if __name__ == "__main__":
    import sys
    if len(sys.argv)==2:
        compare_reviewers(sys.argv[1])
    else:
        with tempfile.TemporaryDirectory() as folder:
            check(Path(folder))
            check_local_reviewer(Path(folder))
