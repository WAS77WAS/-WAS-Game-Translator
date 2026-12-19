"""Build verified private Windows engine assets, independent of system Ollama."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

TAG = "v0.40.23"
SHA = "c43626a8ce01eb4c7b87cc2feca472871ce4acf040c8a3ddccde176e02af8358"


def download(url,dest):
    subprocess.run(["curl.exe","-fLsS","--retry","4","--retry-all-errors",url,"-o",str(dest)],check=True)


def bundle(base):
    engine=base/"engine"
    engine.mkdir(parents=True,exist_ok=True)
    archive=Path("ollama-runtime.zip")
    if not archive.exists():
        download(f"https://github.com/ollama/ollama/releases/download/{TAG}/ollama-windows-amd64.zip",archive)
    with archive.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SHA:
            raise RuntimeError("Engine integrity")
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            if "cuda_v12/" not in item.filename and "vulkan/" not in item.filename:
                z.extract(item,engine)
    assert (engine/"ollama.exe").exists()
    assert (engine/"lib/ollama/cuda_v13/ggml-cuda.dll").is_file()
    download(f"https://raw.githubusercontent.com/ollama/ollama/{TAG}/LICENSE",engine/"OLLAMA_LICENSE.txt")
    download("https://docs.nvidia.com/cuda/eula/index.html",engine/"CUDA-terms.html")
    print("ENGINE",sum(p.stat().st_size for p in engine.rglob("*") if p.is_file()))
    for p in sorted(engine.rglob("*")):
        if p.is_file():
            print("COMPONENT",p.relative_to(engine),p.stat().st_size)
    cache=base/"catalog"
    cache.mkdir(exist_ok=True)
    for tag in ("1.7b","4b-instruct"):
        manifest=cache/(tag+".json")
        download(f"https://registry.ollama.ai/v2/library/qwen3/manifests/{tag}",manifest)
        info=json.loads(manifest.read_bytes())
        print("MODEL",tag,info["layers"][0])
        assert info["layers"][0]["mediaType"]=="application/vnd.ollama.image.model"


if __name__=="__main__":
    bundle(Path(sys.argv[1]))
