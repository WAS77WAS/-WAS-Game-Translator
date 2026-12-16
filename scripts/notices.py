"""Preserve license texts from the actual wheels used for packaging."""
import sys
from importlib import metadata
from pathlib import Path
import shutil

folder = Path("dist/WAS/Notices")
folder.mkdir(parents=True, exist_ok=True)
shutil.copyfile("THIRD_PARTY.md", folder/"THIRD_PARTY.md")
shutil.copyfile(Path(sys.base_prefix)/"LICENSE.txt", folder/"Python.txt")
with (folder/"versions.txt").open("w", encoding="utf8") as out:
    for name in ("PySide6-Essentials", "shiboken6", "Pillow", "pyinstaller"):
        dist = metadata.distribution(name)
        print(name, dist.version, file=out)
        if name == "PySide6-Essentials":
            print("https://download.qt.io/archive/qtforpython/pyside6/"+dist.version+"/",file=out)
            print("https://download.qt.io/archive/qt/"+dist.version.rsplit(".",1)[0]+"/"+dist.version+"/submodules/",file=out)
        found = False
        for entry in dist.files or ():
            if not any(x in entry.name.lower() for x in ("license","copying","notice","lgpl")):
                continue
            source = Path(dist.locate_file(entry))
            if source.is_file() and ".." not in entry.parts and source.suffix not in (".dll",".exe",".pyd"):
                destination = folder/name/entry
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source,destination)
                found = True
        if not found:
            raise RuntimeError("Missing notices for "+name)
