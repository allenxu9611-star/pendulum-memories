"""Local WeChat Moments cover renderer. No network access."""
import argparse
import math
import os
import subprocess
import sys
import tempfile

from datetime import datetime
from pathlib import Path



import imageio_ffmpeg
import json
from PIL import Image, ImageOps, ImageFilter
from pillow_heif import register_heif_opener

register_heif_opener()
BASE = Path(__file__).resolve().parent
SIZE, FPS, STEP = 1080, 30, 36
EXT = {'.jpeg', '.jpg', '.png', '.webp', '.heic', '.heif'}
RES = Image.Resampling.LANCZOS


def photo(path):
    try:
        with Image.open(path) as im:
            im.draft('RGB', (1500, 1500))
            im = ImageOps.exif_transpose(im).convert('RGB')
            return ImageOps.fit(im, (SIZE, SIZE), RES, centering=(.5, .35))
    except Exception as exc:
        raise ValueError(f'照片无法读取，请替换 {path.name}') from exc


watch=Image.open(BASE/'brass.png').convert('RGBA').resize((216,648),RES)
chain=watch.crop((0,31,216,179))
rig=Image.new('RGBA',(216,1092))
for y in range(0,444,148): rig.alpha_composite(chain,(0,y))
rig.alpha_composite(watch,(0,444))
def frame(photos, n):
    i,u=divmod(n,STEP)
    ang=-.342*math.cos(math.pi*u/36)*(-1)**i
    x=540+982*math.sin(ang)
    y=-349+982*math.cos(ang)
    im=photos[i%len(photos)].copy()
    nxt=photos[(i+1)%len(photos)]
    if u>=18:
        im=nxt.copy()
    if abs(u-17.5)<3:
        glow=(3-abs(u-17.5))/3
        im=Image.blend(im.filter(ImageFilter.GaussianBlur(glow*3)),Image.new('RGB',im.size,(255,233,196)),glow*.18)
    layer=rig.rotate(math.degrees(ang),resample=Image.Resampling.BICUBIC,expand=True)
    px=round(x-436*math.sin(ang)-layer.width/2)
    py=round(y-436*math.cos(ang)-layer.height/2)
    alpha=layer.getchannel('A')
    shadow=alpha.filter(ImageFilter.GaussianBlur(9)).point(lambda p:p*.46)
    im.paste((33,16,5),(px+6,py+11,px+6+layer.width,py+11+layer.height),shadow)
    im.paste(layer,(px,py),alpha)
    return im


def render(files, dest, audio=None, report=lambda p:None):
    if not 2<=len(files)<=15:
        raise ValueError('请选择 2～15 张照片')
    if audio and not audio.is_file():
        raise ValueError('找不到所选音乐')
    images = [photo(p) for p in files]
    if len(images)%2:
        images.append(images[-2])
    dest.mkdir(parents=True,exist_ok=True)
    tag = datetime.now().strftime('moments-%Y%m%d-%H%M%S-%f')
    output = dest/(tag+'.mp4')
    total = len(images)*STEP
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        if not audio:
            audio = BASE/'score.wav'

        video = Path(tmp)/'cover.mp4'
        cmd = [imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-f','rawvideo',
               '-pix_fmt','rgb24','-s','1080x1080','-r',str(FPS),'-i','pipe:0',
               '-stream_loop','-1','-i',str(audio.resolve()),'-map','0:v','-map','1:a',
               '-t',str(total/FPS),'-c:v','libx264','-preset','veryfast','-crf','16',
               '-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-af',f'afade=t=out:st={total/FPS-.5}:d=0.5','-movflags','+faststart',str(video)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL,creationflags=0x08000000) as proc:
            try:
                for n in range(total):
                    proc.stdin.write(frame(images,n).tobytes())
                    if n%5==0:
                        report(int(n*100/total))
                proc.stdin.close()
            except BrokenPipeError:
                raise RuntimeError('编码失败，请检查音乐文件或磁盘空间') from None
            if proc.wait():
                raise RuntimeError('导出失败，请检查磁盘空间和音乐格式')
        frame(images,0).save(Path(tmp)/'cover.jpg',quality=96)
        video.rename(output)
        (Path(tmp)/'cover.jpg').rename(output.with_suffix('.jpg'))
    report(100)
    return output



def pick_files():
    # Keep photo paths out of the command line. Windows returns them as UTF-8.
    script = r"""
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$ErrorActionPreference = 'Stop'
[void][Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms')
$photos = New-Object System.Windows.Forms.OpenFileDialog
$photos.Title = '钟摆回忆 | 选 2～15 张照片，按住 Ctrl 多选'
$photos.Multiselect = $true
$photos.Filter = '照片|*.jpg;*.jpeg;*.png;*.webp;*.heic;*.heif'
if ($photos.ShowDialog() -ne 'OK') { exit 0 }
$music = New-Object System.Windows.Forms.OpenFileDialog
$music.Title = '选配乐 | 点取消使用内置音乐'
$music.Filter = '音乐|*.mp3;*.m4a;*.aac;*.wav'
if ([System.Windows.Forms.MessageBox]::Show('要使用自己的音乐吗？选「否」使用内置配乐。','钟摆回忆','YesNo') -eq 'Yes') {
    [void]$music.ShowDialog()
}
[Console]::WriteLine($music.FileName)
foreach ($path in $photos.FileNames) { [Console]::WriteLine($path) }
"""
    p = subprocess.run(["powershell.exe", "-NoProfile", "-STA", "-Command", script],
                       stdout=subprocess.PIPE, check=True)
    lines = p.stdout.decode("utf-8-sig").splitlines()
    if not lines:
        return [], None
    return [Path(s) for s in lines[1:]], Path(lines[0]) if lines[0] else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--out", type=Path, default=BASE/"output")
    parser.add_argument("--music", type=Path)
    parser.add_argument("photos", nargs="*", type=Path)
    args = parser.parse_args()
    if args.demo and args.photos:
        parser.error("请只选样照或自选照片中的一种")
    files = sorted(BASE.glob("sample-??.jpg")) if args.demo else args.photos
    interactive = not files and not args.demo
    if interactive:
        files, track = pick_files()
        if not files:
            sys.exit(0)
        args.music = args.music or track
    try:
        result = render(files, args.out, args.music,
                        lambda p: print(f"\r正在生成封面 {p}%", end="", flush=True))
    except (ValueError, RuntimeError, OSError) as error:
        sys.exit(str(error))
    print("\n", result.resolve(), "\n", result.with_suffix(".jpg").resolve())
    if interactive:
        os.startfile(str(result.parent.resolve()))
