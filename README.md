# 钟摆回忆 · 豆包工作 Skill

选 2～15 张照片，让怀表摆过画面时切换回忆。一次生成微信朋友圈动态封面 MP4 和静态 JPG，尺寸均为 1080 × 1080。

[查看动态样片](https://raw.githubusercontent.com/allenxu9611-star/pendulum-memories/main/preview.mp4) · [下载技能包](https://github.com/allenxu9611-star/pendulum-memories/archive/refs/heads/main.zip)

## 复制给豆包电脑版

打开「新工作任务」，选择「本地电脑」，发送下面这句话。

> 请从 https://github.com/allenxu9611-star/pendulum-memories 安装「钟摆回忆」到我的技能，然后调用它制作微信朋友圈动态封面。打开选图窗口让我自己选照片，生成后把 MP4 和 JPG 给我。

如果当前版本无法通过对话安装，下载上方技能包，在豆包「技能 · 连接器」→「新建」→「上传技能」中选择 ZIP，再发「用钟摆回忆做朋友圈封面，让我自己选图」。

## 使用说明

- Windows 10/11 x64。首次运行联网下载 Python、Pillow、pillow-heif 和 imageio-ffmpeg 到技能目录，之后可本地渲染。
- 按住 Ctrl 多选 JPG、PNG、WebP 或 HEIC。建议人物靠中间。每次摆动 1.2 秒，奇数张时补播倒数第二张，方便循环。
- 视频存入手机相册，打开微信朋友圈，点封面 → 更换封面 → 从相册选择。请在手机上预览裁切。
- 只想看效果时，告诉豆包「调用钟摆回忆，用内置样照生成一版」。

![钟摆回忆封面](preview.jpg)

本项目自写代码采用 [MIT 许可](LICENSE)。第三方依赖遵循各自许可。
