---
name: pendulum-memories
description: 钟摆回忆。用户想做微信朋友圈动态封面、怀表转场视频、照片回忆背景墙时使用。在 Windows 本地让用户选照片，自动生成带音乐的 MP4 和 JPG。
---

# 钟摆回忆

在豆包电脑版的本地工作任务中执行。技能名为「钟摆回忆」。用户要求安装时使用豆包提供的技能安装能力，安装成功后再按请求调用。不要把一次运行说成已安装。

## 运行

1. 定位本文件同目录的 Start.cmd、prepare.py、render.py、brass.png 和 score.wav。如果只有技能文本，从 https://github.com/allenxu9611-star/pendulum-memories/archive/refs/heads/main.zip 获取完整资源，解压到新的可写工作目录，进入包含 SKILL.md 的文件夹。不要覆盖已有文件。
2. 由豆包运行命令。首次需要从 Python 官网及 PyPI 下载经 SHA-256 校验的本地运行依赖，保存在技能目录的 .runtime 中。无需管理员权限。若目录只读，先将技能文件复制到当前任务的可写子目录。不要要求用户手动安装运行环境。
3. 根据用户的请求选择一种模式。在技能根目录使用 PowerShell 运行并等待结束。
   - 用户要自己选照片或未提供照片时，运行 `& .\Start.cmd`，提示在弹窗里按住 Ctrl 多选 2～15 张照片，可以使用内置配乐或自选音乐。取消就停止。
   - 用户明确指定样照时，运行 `& .\Start.cmd --demo`。
   - 用户已提供本地照片时，用 `& .\.runtime\python.exe .\render.py --out $dest @photos`，其中 $dest 为输出目录，$photos 为完整路径数组。首次运行尚无 .runtime 时，用 `& .\Start.cmd --help` 准备依赖，成功后再运行。可用 --music 指定用户选定的音乐。
4. 默认输出在技能目录的 output 文件夹。检查进程退出状态，核对本次新生成的同名 MP4 和 JPG 均非空，再向用户提供两个可点击的文件链接。若失败，说明具体错误。不能用 preview.mp4 或旧文件代替生成结果。

只处理用户选择的文件。不要上传照片，不操作微信，不发布作品。提醒用户将视频存入手机相册，在微信朋友圈点封面，选择更换封面并预览裁切。
