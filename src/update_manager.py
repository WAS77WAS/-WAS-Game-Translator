import re
from version import VERSION

def check(github, REPO):
    def key(tag):
        match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)(?:-beta\.(\d+))?", tag)
        return tuple(int(v or 999999) for v in match.groups()) if match else ()
    releases = github(REPO+"/releases")
    choices = [r["tag_name"] for r in releases if not r["draft"]
               and key(r["tag_name"]) > key(VERSION)
               and any(a["name"] == "WAS-Game-Translator-Setup.exe" for a in r["assets"])]
    return max(choices, key=key, default="")


