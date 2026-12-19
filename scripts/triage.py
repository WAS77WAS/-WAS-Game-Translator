"""Developer-only, offline import and deterministic replay. Never extracts a ZIP."""
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import zipfile
from quality import CATEGORIES, signals
from translation import clean_output

STATES=("New","Under Investigation","Reproduced","Fix Implemented","Verified","Reopened")
LIMIT=48*1024*1024


def parse(path):
    if Path(path).stat().st_size>LIMIT:
        raise ValueError("Archive too large")
    with zipfile.ZipFile(path) as z:
        files=z.infolist()
        if len(files)>40 or sum(i.file_size for i in files)>LIMIT:
            raise ValueError("Expanded size")
        names=set()
        for i in files:
            if (i.flag_bits & 1 or i.compress_type not in (0,8) or
                not re.fullmatch(r"(?:[a-z][a-z-]*\.(?:jsonl?|csv|txt|md|html|log)|screenshots/[a-f0-9]{32}\.png)",i.filename)
                or i.filename in names or (i.external_attr>>16)&0o170000==0o120000):
                raise ValueError("Unsafe entry")
            names.add(i.filename)
        if z.testzip():
            raise ValueError("CRC failure")
        def data(name):
            return json.loads(z.read(name).decode("utf8"))
        summary=data("session-summary.json")
        if not isinstance(summary,dict) or summary.get("text") is not True:
            raise ValueError("Detailed text consent required")
        rows={}
        for line in z.read("translation-history.jsonl").splitlines():
            if len(line)>32768 or len(rows)>=20000:
                raise ValueError("Row limit")
            r=json.loads(line)
            if not isinstance(r,dict) or not re.fullmatch("[a-f0-9]{32}",str(r.get("id",""))) or r["id"] in rows:
                raise ValueError("Invalid history id")
            fields={k:r.get(k,"") for k in ("source","raw","arabic","route")}
            if any(not isinstance(s,str) or len(s)>600 for s in fields.values()):
                raise ValueError("Invalid evidence")
            rows[r["id"]]=dict(**fields,issues=[])
        for name in ("suspected-errors.json","translation-errors.json"):
            items=data(name)
            if not isinstance(items,list) or len(items)>50000:
                raise ValueError("Invalid issues")
            for obj in items:
                if not isinstance(obj,dict) or obj.get("id") not in rows or obj.get("category") not in CATEGORIES:
                    raise ValueError("Invalid issue")
                rows[obj["id"]]["issues"].append(obj["category"])
        for mark in data("user-reported-errors.json"):
            snapshot=mark["snapshot"]
            target=snapshot.get("display") or snapshot.get("previous_display") or {}
            for key in target.get("ids",[]):
                if key in rows:
                    rows[key]["issues"].append("user")
        return rows


def import_file(db,path):
    rows=parse(path)
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, evidence TEXT, state TEXT, expected TEXT)")
        for key,row in rows.items():
            db.execute("INSERT OR IGNORE INTO cases VALUES(?,?,?,NULL)",(key,json.dumps(row),"New"))
    return len(rows)


def replay(db):
    for key,data,state,expected in db.execute("SELECT * FROM cases"):
        row=json.loads(data)
        before=row["arabic"]
        after=clean_output(row["source"],row["raw"]) if row["raw"] else None
        flags=signals(row["source"],after) if after is not None else None
        yield dict(id=key,state=state,original_flags=row["issues"],before=before,after=after,
                   flags=flags,exact_reference_match=after==expected if expected and after is not None else None,
                   inspect="recognition.py" if "ocr" in row["issues"] else
                   "pipeline.py" if {"timing","stale","missing"} & set(row["issues"]) else
                   "translation.py and context_engine.py")


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("database")
    parser.add_argument("--archive")
    parser.add_argument("--case")
    parser.add_argument("--state",choices=STATES)
    parser.add_argument("--expected")
    args=parser.parse_args()
    with sqlite3.connect(args.database) as db:
        if args.archive:
            import_file(db,args.archive)
        if args.case and args.state:
            db.execute("UPDATE cases SET state=?, expected=COALESCE(?,expected) WHERE id=?",
                       (args.state,args.expected,args.case))
        for result in replay(db):
            print(json.dumps(result,ensure_ascii=False))
