# Wuxi Fig · 吾析绘图

**English** · [简体中文](README.zh-CN.md)

Wuxi Fig is a diagramming skill for coding agents. Product managers can walk a team through a workflow and its edge cases. Developers can illustrate system architecture, service calls and data relationships.

Tell the agent who will read the diagram and what they need to understand. It picks a view and draws the SVG with Python. Keep the script alongside the diagram in your repo so you can revise it when an API or a business rule changes.

## Why did two taps on Pay result in one charge?

A customer taps Pay, waits for the page to time out and taps again. Follow the two messages from the merchant to the provider. The first requests a charge. The second checks the status of the original payment, `P-42`.

![Checkout sends two requests. The merchant requests a charge on the first tap and checks payment P-42 on the second.](images/payment.en.gif)

For a product review, switch to the [checkout diagram](images/checkout.en.svg). It shows that the provider has already charged the customer while the screen still says “Pending.”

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
