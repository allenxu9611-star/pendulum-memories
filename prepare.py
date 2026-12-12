"""Install pinned Windows wheels into the embedded interpreter only."""
import hashlib
from pathlib import Path
import subprocess
import zipfile

root = Path(__file__).resolve().parent / ".runtime"
wheels = [
    ("Pillow", "50/e2/7ad17747517e4c813dca78257d6bb593466f8231baf1384bc98d92745edb/pillow-13.0.0-cp314-cp314-win_amd64.whl",
     "f7cbb7a64e7ec664775195e4f81923bc8a93d9451b963f844e59118f63147a7a"),
    ("pillow-heif", "7c/c8/aa002a6f1d872262c2e53b5ecf6f0b0e511cce9b6b066daeecfccc5f3375/pillow_heif-1.9.0-cp314-cp314-win_amd64.whl",
     "d662256ccc7648909d6240b7b399c9f3e64cb44bc717045cbd39114577299e36"),
    ("imageio-ffmpeg", "d9/07/73b19acba7237928a8199c5526d9370b842bf51db457c4cbe835d7d2b9cd/imageio_ffmpeg-0.8.2-py3-none-win_amd64.whl",
     "c5d528e1daa9c17c71d7a600c31e1a0983ca739a20dd014159b2b7431b0b1ea7"),
]
for name, url, digest in wheels:
    print("Preparing", name, flush=True)
    wheel = root / (name + ".whl")
    subprocess.run(["curl.exe", "-fLsS", "--retry", "2", "--connect-timeout", "20",
                    "--max-time", "300", "https://files.pythonhosted.org/packages/" + url,
                    "-o", str(wheel)], check=True)
    if hashlib.sha256(wheel.read_bytes()).hexdigest() != digest:
        raise RuntimeError(name + " SHA256 mismatch")
    with zipfile.ZipFile(wheel) as archive:
        archive.extractall(root)

import shutil
for dll in root.glob('pillow_heif-*.data/platlib/*.dll'):
    shutil.copyfile(dll, root / dll.name)

import imageio_ffmpeg
from PIL import Image
import pillow_heif
pillow_heif.register_heif_opener()

assert Path(imageio_ffmpeg.get_ffmpeg_exe()).is_file()
(root / "ready").write_text("1", encoding="ascii")

