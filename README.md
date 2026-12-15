# Wuxi Fig · 吾析绘图

**English** · [简体中文](README.zh-CN.md)

Ask your coding agent for a diagram and the Python script that draws it. When the retry policy changes, edit the script and regenerate the SVG.

![A job fails on the first attempt, waits, returns to the queue and succeeds on the second attempt](images/state.en.gif)

## Install in your project

> Copy the entire `skills/wuxi-fig` directory from https://github.com/foxLumen/wuxi-fig into `.agents/skills/` in this project. If a copy already exists, compare it first.

For Codex, run this from your project root. It disables install telemetry but still [checks the audit report](examples/README.md).

```sh
DO_NOT_TRACK=1 npx skills@1.5.21 add foxLumen/wuxi-fig --skill wuxi-fig -a codex
```

Reopen the project and try changing the retry policy above.

> Use wuxi-fig to adapt the retry example. Wait 30 seconds before requeuing a failed job. After three consecutive failures, send it for manual review. Save the Python script alongside the SVG with English labels.

## Run the example with Python

Run this from the downloaded repository root. SVG output only requires Python 3.9 or later.

```sh
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg --lang en
```

To reproduce the animation, you also need Pillow and a local renderer. The [example guide](examples/README.md) includes the command and eight examples, including a booking check-in diagram. The skill instructions and default labels are in Chinese. Use `--lang en` for English labels.

[Examples, export and tool comparison](examples/README.md) · [Skill instructions (Chinese)](skills/wuxi-fig/SKILL.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
