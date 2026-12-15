# 支付超时后，用户和系统分别经历了什么？

[首页](../README.zh-CN.md) · [English](README.md)

这个例子假设支付渠道已经扣款，商户没收到回执。用户等到页面超时，又点了一次。两张图用的是同一笔虚构交易。

**给产品经理看。** 页面显示“结果待确认”时，渠道已经扣了一次。第二次点击后，页面变成“已支付”，累计扣款笔数仍然是 1。

![支付中、结果待确认和已支付三个状态对应的累计扣款笔数依次是零、一、一。](../images/checkout.zh-CN.svg)

**给开发者看。** 看回执在哪里中断，再看第二次点击后的请求。两次都用支付单号 `P-42`，只有第一次发起扣款。

![第一次支付成功但回执丢失，第二次只查原支付单状态。](../images/payment.zh-CN.svg)

两张图和首页动画都来自 [payment.py](payment.py)。在下载的仓库根目录运行。SVG 只需要 Python 3.9 或更高版本，英文版加 `--lang en`。

```sh
python3 examples/payment.py checkout checkout.svg
python3 examples/payment.py sequence payment.svg
```

要演示“查单后仍然没有结果”，可以让助手对照项目规则，在脚本里补出这条分支，重新生成两张图。先确认页面应该显示什么，避免把未确认的处理方式画成事实。

## 同一张图换四种风格

下面用内置的任务重试状态图做对照。八个内置示例都能用 `draw_example.py --style` 选择画风。支付案例有独立脚本 `payment.py`，它没有这个参数。

![学术、手绘、漫画和工程蓝图四种风格下，任务暂时失败后都进入待重试状态。](../skills/wuxi-fig/references/styles.zh-CN.svg)

在仓库根目录运行，生成四份独立的 SVG。只安装了技能时，把下面命令里的 `skills/` 换成 `.agents/skills/`。

```sh
for style in academic handdrawn anime tech; do
  python3 skills/wuxi-fig/scripts/draw_example.py state "retry-$style.svg" --style "$style"
done
```

写技术文档可以用学术风（`academic`，默认），开会讨论方案用手绘风（`handdrawn`）。讲解失败分支时，漫画风（`anime`）会把错误标在醒目的对话框里。工程蓝图（`tech`）用深色网格和浅色连线，适合展示系统连接。

## 八个内置示例

```sh
python3 skills/wuxi-fig/scripts/draw_example.py interaction check-in.svg
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg --style tech --frames-dir frames
```

第一条命令生成[门店协作图](../images/interaction.zh-CN.svg)。第二条生成任务重试状态图和六帧 SVG。加 `--lang en` 切换英文。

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
python3 examples/payment.py sequence payment.gif
python3 skills/wuxi-fig/scripts/export_diagram.py payment.svg -o payment.png --scale 2
python3 skills/wuxi-fig/scripts/export_diagram.py frames/*.svg -o steps.gif
```

第一条命令重画首页的支付时序动画，共七帧，每帧 1.2 秒，循环播放。最后一条按参数顺序合成已有帧，默认播放一次。每组帧单独放一个空目录，以免混入旧图。需要 JPEG 时，把 PNG 输出文件名改成 `payment.jpg`。

只渲染可信、标明像素尺寸且不依赖外部资源的静态 SVG。要保留旧图，请使用新文件名。一次最多 120 帧，单个 SVG 不超过 4 MiB，合计不超过 16 MiB。缩放后的单边上限为 8192 像素，单帧最多 1600 万像素，合计最多 3200 万像素。

## 怎么选绘图工具

| 下一次改图时要做什么 | 适合的工具 |
| --- | --- |
| 在同一套坐标上调整业务分支、逐帧演示重试过程 | Wuxi Fig，布局和动画帧由脚本维护 |
| 在 Markdown 里补一小段时序 | [Mermaid](https://github.com/mermaid-js/mermaid) |
| 依赖关系经常增删，需要自动排版 | [Graphviz](https://graphviz.org/) 或 [D2](https://github.com/d2lang/d2) |
| 开会时一起画草图，或交给同事拖动编辑 | [Excalidraw](https://github.com/excalidraw/excalidraw) 或 [draw.io](https://www.drawio.com/) |

## 安装与数据处理

已下载源码时，可以把整个 `skills/wuxi-fig` 目录复制到项目的 `.agents/skills/`，这一步无需联网。先检查有没有同名目录，升级前备份本地改动。把自己的脚本放在技能目录外，方便以后单独卸载。再分发时保留 [MIT 许可](../LICENSE)。

首页的 `DO_NOT_TRACK=1` 只关闭 `skills@1.5.21` 的安装事件上报。通过仓库名安装时，工具仍会访问 npm、GitHub，并向 `add-skill.vercel.sh/audit` 查询公开仓库名和技能名对应的审计结果。

绘图脚本在本机运行，不收集使用数据。Chrome 使用临时配置目录。助手向模型服务商发送哪些内容，取决于客户端设置。

在仓库根目录运行 `python3 -B -m unittest discover -s tests`，加环境变量 `WUXI_BITMAPS=1` 可同时测试位图导出。本次在 macOS 上用 Chrome 和 Pillow 测过位图，其他系统和 librsvg 渲染器尚未验证。
