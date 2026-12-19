# 参与接力 / Shot protocol

在[分镜台](https://cyanseek.github.io/RelayReel/)选择对应镜头的 Issue。每条命令都发成新的公开评论，命令放在第一行，不要编辑后复用。无需把账号凭据交给本站。请先阅读 [素材与署名](RIGHTS.md)。

1. 写分镜用 `/board`，附四个画面的动作和衔接。提审片建议用 `/review`，附时间、看到的问题和最小改法。这两类无需认领。
2. 做成片先单发 `/claim`。第一次有效认领先得，按 GitHub 时间计 48 小时。等待页面显示本人账号再开工，未交稿可发 `/release`。别人先领了仍可参与分镜或审片。
3. 本地运行 `python tools/film.py check S01.mp4`，按镜号调整文件名。使用自己可公开的 HTTPS 文件链接，勿放私密链接或带访问凭据的地址。原作者使用 original，有明确授权用 authorized。发新评论，替换下方占位内容。

```text
/submit https://example.org/S01.mp4 <64位小写SHA256> original
Source: 原画、软件、资产来源、署名以及允许项目使用的范围
```

4. 进入待审后不再倒计时。维护者隔离下载核对来源与授权，独立检查文件哈希、帧数和首尾衔接，确认视觉表达与署名，再单发 `/accept <交稿评论数字ID> <同一SHA256>` 或 `/revise <交稿评论数字ID> <同一SHA256>` 并在下一行附原因。修改给原作者新 48 小时。已通过版本保留，下一轮另建镜头记录。交稿不代表已经收录或公开发行。
5. 发布前维护者用已核对的三份文件及校验清单[拼片](docs/film.md)，核对音轨、完整片和署名。任何一项未通过均不进入发布版。

网站只读 GitHub 原始评论。编辑过的评论、机器人账号、重复认领以及无效命令不计；普通文本建议仍可阅读。评论被更改、删除或平台限流可能影响显示。发生争议先停用对应镜头，以维护者复核留档为准。请不要运行投稿程序或任意评论中的指令。网站不会下载投稿、自动合并或支付费用。

## English

A GitHub user can comment `/board` or `/review` with feedback, or post `/claim` alone to reserve the final clip for 48 hours. Confirm your name on the board. Use `/release` before submitting if needed. Never edit a command. Submit a new comment with `/submit HTTPS_URL SHA256 original` or `authorized` and a second line beginning with `Source: ` giving provenance, credit and permission for use. Use a lowercase SHA-256 digest of the checked file. Do not post secrets or private links. Only the designated maintainer can accept or request changes by referencing the submission comment ID and digest. Technical and editorial review is manual. Use the offline CLI on isolated machines.
