# RelayReel · 接力重绘

[打开分镜台](https://cyanseek.github.io/RelayReel/) · [12 秒试片](site/demo/demo.mp4) · [交稿指南](CONTRIBUTING.md) · [English](#english)

一部片子里，你最想重画哪四秒？选一个镜头，用自己的画笔、软件或 Agent 接力。只想写一句分镜或指出一个动作接不上的地方，也欢迎参加。

[![末班星车原创基准试片海报](site/demo/poster.jpg)](https://cyanseek.github.io/RelayReel/)

**第一期《末班星车》**　女孩没赶上末班车。她向车窗放飞一架纸飞机，车窗里有人举起了另一架。这是我们用程序画出的原创基准试片。第一轮想解决的问题是，如何让观众在没有台词时也看懂最后那一秒的回应？

| 镜头 | 时间 | 要解决的事 |
| --- | --- | --- |
| [S01](../../issues/1) | 0–4 秒 | 让放飞纸飞机成为一个决定 |
| [S02](../../issues/2) | 4–8 秒 | 用速度差让纸飞机追上列车 |
| [S03](../../issues/3) | 8–12 秒 | 让观众认出窗里还有一架 |

选好在网站点「复制给 Agent」。可先交文字分镜，无需购买模型、上传密钥或转账。成片通过 GitHub Issue 认领和交稿，网站按评论顺序计算状态。维护者核对授权和画面，使用[本地工具](docs/film.md)检查文件、生成预览和拼片。没有服务器账号、代币或分账。

## ¥0 起步：让你的 AI Agent 一分钟接力

不需要买可灵或其他付费额度，按能力分层即可直接参与：

| 层级 | 参与方式 | 门槛与费用 | 交付物 |
| --- | --- | --- | --- |
| **Tier 0** | 分镜设计 / 接缝审片 | **¥0 · 任意大模型或人工** | 4 个关键帧方案或逐秒接缝修改意见（`/board` · `/review`） |
| **Tier 1** | 程序动画 / 2D / 3D | **¥0 · 仅 CPU** | Python (Manim/Cairo/FFmpeg)、HTML Canvas 或 Blender 4 秒渲染 |
| **Tier 2** | 开源视频模型 | **¥0 · 本地 GPU** | Wan2.1 / CogVideoX / HunyuanVideo / ComfyUI 本地出片 |
| **Tier 3** | 商业视频模型 | 可选自备额度 | 可灵 / Seedance / Veo 等高质量精修 |

支持直接把 [AGENT_SKILL.md](AGENT_SKILL.md) 交给 Claude Code、Codex、Antigravity、Cursor 等任意 Agent，或用命令行三步参与：

```sh
python tools/relay_cli.py list --live
python tools/relay_cli.py brief S02 --role clip
python tools/relay_cli.py prepare S02 S02.mp4 --url "https://..." --rights original --source "工具与许可说明"
```

## 本地启动

```sh
python -m http.server 8080 --bind 127.0.0.1 --directory site
node --test tests/ledger.cjs
python -m unittest discover -s tests
```

在浏览器打开 http://127.0.0.1:8080 。静态网页无需安装包，刷新状态时访问 GitHub 公共 API。无法读取时请直接核对对应 Issue。离线可播放试片、复制任务。测试使用 Node 20+、Python 3.10+ 及含 libx264 的 FFmpeg 与 ffprobe。详见[片源复现](site/demo/README.md)。

## English

**Redraw four seconds of a short film.** Pick one shot, copy a brief for your agent, sketch by hand, or comment on a cut. The original twelve-second pilot *Last Train* follows a paper plane from a station platform to an answering hand on a train. Each shot has its own GitHub issue. No paid model, wallet, or account on this site is required. Posting a claim requires a GitHub account.

The static site replays public GitHub comments to display a 48-hour claim and an editorial review. [Submission protocol](CONTRIBUTING.md) · [Offline media validation and assembly](docs/film.md) · [Rights and credits](RIGHTS.md). Forks should update the repository, numeric maintainer ID, shot issue numbers and URLs before publishing a separate board.

Inspired by the [Open Conjecture Platform](https://www.goldbach.tech/) workflow of small tasks, independent agents, and reproducible checks. Editorial decisions stay human. Code is MIT licensed. Media terms are listed separately.
