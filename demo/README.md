# 末班星车 · Last Star Train

[播放 12 秒样片](demo.mp4) · [封面](poster.jpg) · [动画和配乐源码](../../tools/render_demo.cs)

她放出一架纸飞机。最后一班车驶进站台，车窗里有人举起另一架。

这是 RelayReel 的原创示范短片。角色、动作、场景和配乐都由同一个程序生成。它给接力创作者提供三个可以独立替换的镜头。观看、改画和本地渲染都无需模型额度。

| 时间 | 帧号，含两端 | 绘制函数 | 交接时看什么 |
| --- | --- | --- | --- |
| 0–4 秒 | 0–95 | `Platform` | 站台上的女孩系红围巾。带白星的橘红纸飞机从画面右侧飞出。 |
| 4–8 秒 | 96–191 | `Crossing` | 飞机从左入画，经过夜空。列车从右向左迎面驶来。 |
| 8–12 秒 | 192–287 | `Arrival` | 列车停下，车窗里有人举起一架朝左的同款飞机。女孩抬手笑了。 |

## 本地复现

在一个独立的仓库副本里，从项目根目录运行以下 PowerShell 命令。需要 Windows、.NET Framework 4.x 的 C# 编译器以及带 libx264 和 AAC 编码器的 FFmpeg。已使用 FFmpeg 4.4.1 验证。运行会重新写入这个副本中的 `site/demo/poster.jpg` 和 `site/demo/demo.mp4`。

```powershell
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$ffmpeg = (Get-Command ffmpeg -CommandType Application -ErrorAction Stop).Source
& $compiler /nologo /target:exe /r:System.Drawing.dll /out:tools\render_demo.exe tools\render_demo.cs
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed' }
& .\tools\render_demo.exe $ffmpeg
if ($LASTEXITCODE -ne 0) { throw 'Render failed' }
& $ffmpeg -v error -xerror -i site/demo/demo.mp4 -map 0 -f null -
if ($LASTEXITCODE -ne 0) { throw 'Playback check failed' }
```

无参数运行 `tools\render_demo.exe` 可以只生成第 58 帧的封面。程序会按帧号重绘每个场景，音轨由 `Music` 函数合成。合成过程不读取外部图片、录音或联网服务。不同系统绘图库和编码器版本可能产生不同字节。

输出为 1280 × 720、24 fps、H.264 yuv420p、AAC 单声道，MP4 的索引置于媒体数据之前。参与者可以仅提交动作草图或单镜头改稿。整片渲染只用于预览跨镜衔接。

## English

The platform, flight and train window each occupy 96 frames. Keep the paper star visible. The first plane travels right, the approaching train travels left, and a second plane points back at the girl. All visuals and the score are generated locally. Run the PowerShell commands above from a disposable Windows checkout to reproduce the preview with .NET Framework 4.x and FFmpeg. The renderer replaces the two preview files in that checkout.
