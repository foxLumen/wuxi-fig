# Wuxi Fig · 吾析绘图

[English](README.md) · **简体中文**

让编程助手画一张业务流程图，保留 Python 脚本和 SVG。重试规则变了，改脚本就能重画。

![任务首次执行失败，等待后重新入队，第二次执行成功](images/state.zh-CN.gif)

## 在当前项目安装

> 从 https://github.com/foxLumen/wuxi-fig 把完整的 `skills/wuxi-fig` 目录复制到当前项目的 `.agents/skills/` 下。已有同名技能时，先比较差异。

用 Codex 时，也可以在项目根目录运行。下方命令关闭安装事件上报，仍会[查询审计结果](examples/README.zh-CN.md)。

```sh
DO_NOT_TRACK=1 npx skills@1.5.21 add foxLumen/wuxi-fig --skill wuxi-fig -a codex
```

重开项目后，试着给上面的重试流程加一条规则。

> 用 wuxi-fig 修改任务重试示例。临时失败后等 30 秒再入队，连续失败三次就转人工。把 Python 源码和 SVG 放在一起。

## 用 Python 重画

在下载的仓库根目录运行。生成 SVG 只需要 Python 3.9 或更高版本。

```sh
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg
```

要重画首页动图，需要 Pillow 和本机渲染器。[示例指南](examples/README.zh-CN.md)里有完整命令，还有预约核销协作图等八个示例。加 `--lang en` 切换成英文。

[示例、导出与工具选型](examples/README.zh-CN.md) · [技能说明](skills/wuxi-fig/SKILL.md) · [安全](SECURITY.md) · [MIT 许可](LICENSE)
