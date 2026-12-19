# 《末班星车》镜头交付 · Shot delivery

用任何能导出 MP4 的工具完成一镜。免费工具就可以参加。先在自己的电脑上检查，审片人核准后再拼片。全程离线，无需账号或模型密钥。

Bring a four-second shot from any editor. Check it locally, send the original and its receipt to the reviewer, then assemble only approved files. The CLI works offline without a paid model.

## 1 · 检查和预览 / Check and preview

从仓库根目录运行。需要 Python 3.10+ 和已加入 PATH 的 FFmpeg、ffprobe，编码器需支持 libx264。三个镜头按 S01、S02、S03 排列。每个镜头只含一条 H.264 视频流，MP4、1280 × 720、yuv420p、方形像素、无旋转。时间从零开始，恒定 24 fps，恰好 96 帧，不带音轨、字幕轨或附件。每镜最多 128 MiB。

Run from the repository root with Python 3.10+, FFmpeg with libx264 and ffprobe on PATH. Deliver one standalone MP4 per shot, up to 128 MiB each. Use one H.264 video track at 1280 × 720, yuv420p, square pixels, no rotation, constant 24 fps, 96 frames starting at zero. Omit audio, subtitles and attachments.

```sh
python tools/film.py check S01.mp4
python tools/film.py preview S01.mp4 review-01.mp4
```

读标准输出的 JSON。成功时退出码为 0，`ok` 为 true。请保留顶层 `sha256`，它对应原件。`preview` 下的是 640 × 360 预览的参数和哈希。失败时退出码为 1，按 `error` 提示检查后重试。换文件名可保留旧输出。

Check JSON on stdout. Exit 0 means success. Keep the top-level `sha256` of the original. The nested `preview` receipt describes the 640 × 360 proxy. Exit 1 includes an `error` field. Choose a new output name for each revision.

## 2 · 核准与拼片 / Approve and assemble

审片人核对授权、动作衔接、风格与署名，亲自对三个原件运行 `check` 后，将下方占位符换成对应的 64 位小写 SHA-256。将 `approved.json` 与三个同名原件放在同一目录。清单由审片人保管，独立于投稿。技术检查无法判定版权或艺术质量。

Review rights, continuity, style and credits. As reviewer, run `check` on each original and replace each placeholder with the corresponding 64-character lowercase SHA-256. Keep your own trusted `approved.json` next to S01.mp4, S02.mp4 and S03.mp4. Technical validation cannot establish permission or artistic merit.

```json
{
  "S01": "<S01 sha256>",
  "S02": "<S02 sha256>",
  "S03": "<S03 sha256>"
}
```

```sh
python tools/film.py assemble approved.json reel.mp4
python -B -m unittest discover -s tests -p test_film.py -v
```

拼片按镜号重验原件、核对哈希，再重新编码为 12 秒、288 帧的无声视频，最后复核输出。其他项目可调整 `tools/film.py` 开头的顺序、尺寸、帧率及每镜帧数，并同步更新测试。

Assembly verifies each approved hash and decodes each original in shot order. It re-encodes and rechecks the silent 12-second, 288-frame result. For another project, edit the shot order, dimensions, rate and frames per shot at the top of `tools/film.py` and adapt the tests.

## 投稿隔离 / Handling submissions

只接收工作目录内的相对路径。拒绝网址、父目录跳转、链接和已有输出。请用可信来源的工具处理素材。对陌生投稿，建议使用无网络、无密钥、限制资源的独立环境，保持 FFmpeg 更新。工具本身不提供系统隔离。

Use local relative paths in a trusted working directory. URLs, parent traversal, links and existing outputs are rejected. For untrusted submissions use up-to-date trusted binaries in an isolated environment with no network or credentials and with resource limits. The CLI does not provide an OS sandbox.
