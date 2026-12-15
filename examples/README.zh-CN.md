# 从示例开始画图

[首页](../README.zh-CN.md) · [English](README.md)

在下载的仓库根目录运行下面的命令。已安装到项目时，把路径开头的 `skills/` 换成 `.agents/skills/`。生成 SVG 只需 Python 3.9 或更高版本。

```sh
python3 skills/wuxi-fig/scripts/draw_example.py interaction check-in.svg
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg --style tech --frames-dir frames
```

第一条命令生成下面的核销图。第二条生成重试状态图，并把六帧动画分别保存成编号的 SVG。加 `--lang en` 切换英文。`--style` 可选 `academic`（默认）、`handdrawn`、`anime` 或 `tech`，见[风格样张](../skills/wuxi-fig/references/styles.png)。

![预约核销协作图。首次扫码后入场，重复扫码时核对原记录](../images/interaction.zh-CN.svg)

| 示例 | 图里能看到什么 |
| --- | --- |
| `interaction` | 重复扫码时，顾客、店员和预约系统分别做什么 |
| `state` | 任务失败后怎样重新入队 |
| `sequence` | 一次检索中，页面、服务和索引依次收发哪些消息 |
| `architecture` | 在线检索和离线建索引共用哪份数据 |
| `topology` | 办公网怎样接入运营商网络 |
| `context` | 谁保管预约凭证，谁负责发通知 |
| `journey` | 读者没收到取书通知时还能去哪儿查 |
| `entity` | 一条预约最多能有几条核销记录 |

要画自己的业务，可以从 [draw_example.py](../skills/wuxi-fig/scripts/draw_example.py) 或 [scenario_layouts.py](../skills/wuxi-fig/scripts/scenario_layouts.py) 复制对应函数，把自己的脚本和 SVG 存在一起。改长标签后，检查文字间距，在脚本里调整坐标。

## 导出动画或位图

本机需安装 Pillow，以及 `rsvg-convert` 或 Chrome/Chromium。中文出图还需要中文字体。`state`、`sequence` 和 `interaction` 提供内置动画。

```sh
python3 skills/wuxi-fig/scripts/draw_example.py state retry.gif --duration 1200 --loop 0
python3 skills/wuxi-fig/scripts/export_diagram.py check-in.svg -o check-in.png --scale 2
python3 skills/wuxi-fig/scripts/export_diagram.py frames/*.svg -o steps.gif
```

第一条命令生成六帧循环动画，每帧停留 1.2 秒。最后一条按参数顺序合成已有帧，默认播放一次。每组帧单独放一个空目录，以免混入旧图。需要 JPEG 时，把 PNG 输出文件名改成 `check-in.jpg`。

只渲染可信、标明像素尺寸且不依赖外部资源的静态 SVG。要保留旧图，请使用新文件名。一次最多 120 帧，单个 SVG 不超过 4 MiB，合计不超过 16 MiB。缩放后的单边上限为 8192 像素，单帧最多 1600 万像素，合计最多 3200 万像素。

## 怎么选绘图工具

| 下一次改图时要做什么 | 适合的工具 |
| --- | --- |
| 在同一套坐标上调整业务分支、逐帧演示重试过程 | Wuxi Fig，布局和动画帧由脚本维护 |
| 在 Markdown 里补一小段时序 | [Mermaid](https://github.com/mermaid-js/mermaid) |
| 依赖关系经常增删，需要自动排版 | [Graphviz](https://graphviz.org/) 或 [D2](https://github.com/d2lang/d2) |
| 开会时一起画草图，或交给同事拖动编辑 | [Excalidraw](https://github.com/excalidraw/excalidraw) 或 [draw.io](https://www.drawio.com/) |

## 安装和数据去向

已下载源码时，可以把整个 `skills/wuxi-fig` 目录复制到项目的 `.agents/skills/`，这一步无需联网。先检查有没有同名目录，升级前备份本地改动。把自己的脚本放在技能目录外，方便以后单独卸载。再分发时保留 [MIT 许可](../LICENSE)。

首页的 `DO_NOT_TRACK=1` 只关闭 `skills@1.5.21` 的安装事件上报。通过仓库名安装时，工具仍会访问 npm、GitHub，并向 `add-skill.vercel.sh/audit` 查询公开仓库名和技能名对应的审计结果。

绘图脚本在本机运行，不收集使用数据。Chrome 使用临时配置目录。助手向模型服务商发送哪些内容，取决于客户端设置。

在仓库根目录运行 `python3 -B -m unittest discover -s tests`，加环境变量 `WUXI_BITMAPS=1` 可同时测试位图导出。本次在 macOS 上用 Chrome 和 Pillow 测过位图，其他系统和 librsvg 渲染器尚未验证。
