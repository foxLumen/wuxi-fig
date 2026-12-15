# Wuxi Fig · 吾析绘图

**English** · [简体中文](README.zh-CN.md)

Wuxi Fig helps coding agents **choose a diagram based on what the reader needs to know**. Looking at the same workflow, a product manager might ask where a customer got stuck. A developer might ask which call failed.

The agent checks the code, API contracts and business rules, then draws the SVG with Python. Keep the script alongside the diagram in Git so you can redraw it when the workflow changes.

## Why did two taps on Pay result in one charge?

**Developers can trace the calls in the sequence diagram.** The red arrow points back to the merchant. The × shows that the reply was lost in transit. When the customer taps Pay again after a timeout, the merchant only checks payment `P-42`.

![The first charge succeeds but the reply is lost. The second tap checks the original payment and the provider confirms it was paid.](images/payment.en.gif)

**Product managers can check the [checkout diagram](images/checkout.en.svg).** The screen still says “Pending” after the provider has charged the customer.

[Static diagrams and commands](examples/README.md) · [Python source](examples/payment.py) · [Eight built-in examples](examples/README.md#eight-built-in-examples)

## Install in your project

Ask your coding agent to install the skill.

> Copy the entire `skills/wuxi-fig` directory from https://github.com/foxLumen/wuxi-fig into `.agents/skills/` in this project. If a copy already exists, compare it first.

For Codex, you can also run this from your project root. It disables install telemetry but still [checks the audit report](examples/README.md#installation-and-data-handling).

```sh
DO_NOT_TRACK=1 npx skills@1.5.21 add foxLumen/wuxi-fig --skill wuxi-fig -a codex
```

Reopen your project and try a diagram based on your own code.

> Use wuxi-fig to draw a sequence diagram for a payment timeout. Check the API definitions in this repo. Show which calls request a charge and which only check status. List anything you can’t verify. Save the Python script and SVG together, with English labels.

## Redraw the example

Run this from the downloaded repository root. SVG output only needs Python 3.9 or later.

```sh
python3 examples/payment.py sequence payment.svg --lang en
```

The skill instructions and default labels are in Chinese. PNG, JPEG and GIF exports also need Pillow and a local renderer.

[Examples, export and tool comparison](examples/README.md) · [Skill instructions (Chinese)](skills/wuxi-fig/SKILL.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
