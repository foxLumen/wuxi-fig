# Wuxi Fig · 吾析绘图

[English](README.md) · **简体中文**

Wuxi Fig 是给编程助手用的绘图技能，**按读者想弄清的问题选图**。评审同一个流程，产品经理关心用户在哪一步卡住了，开发者关心哪次调用出了问题。

助手对照项目代码、接口约定和业务规则，用 Python 生成 SVG。把脚本和图一起放进仓库，流程变了就能改脚本重画。

## 点两次支付，为什么只扣了一次钱？

**开发者看时序图。** 红色箭头指向商户，线上的 × 表示扣款成功后回执在途中丢失。用户在页面超时后再点支付，商户只查询原支付单 `P-42`。

![第一次扣款成功，回执丢失。第二次点击只查原支付单，渠道确认已支付。](images/payment.zh-CN.gif)

**产品经理看[页面状态图](images/checkout.zh-CN.svg)。** 收银台还显示“结果待确认”时，渠道已经扣了款。

[静态图和重画命令](examples/README.zh-CN.md) · [绘图脚本](examples/payment.py) · [八个内置示例](examples/README.zh-CN.md#八个内置示例)

## 在当前项目安装

把这句话发给编程助手。

> 从 https://github.com/foxLumen/wuxi-fig 把完整的 `skills/wuxi-fig` 目录复制到当前项目的 `.agents/skills/` 下。已有同名技能时，先比较差异。

用 Codex 时，也可以在项目根目录运行。下方命令关闭安装事件上报，仍会[查询审计结果](examples/README.zh-CN.md#安装与数据处理)。

```sh
DO_NOT_TRACK=1 npx skills@1.5.21 add foxLumen/wuxi-fig --skill wuxi-fig -a codex
```

重开项目，试试让助手根据自己的项目画图。

> 用 wuxi-fig 画一次支付超时后的请求时序。对照项目里的接口定义，标出哪里发起扣款、哪里只查结果。找不到依据的地方列出来。把 Python 脚本和 SVG 放在一起。

## 直接重画示例

在下载的仓库根目录运行。生成 SVG 只需要 Python 3.9 或更高版本。

```sh
python3 examples/payment.py sequence payment.svg
```

加 `--lang en` 切换英文。导出 PNG、JPEG 或 GIF 还需要 Pillow 和本机渲染器。

[示例、导出与工具选型](examples/README.zh-CN.md) · [技能说明](skills/wuxi-fig/SKILL.md) · [安全](SECURITY.md) · [MIT 许可](LICENSE)
