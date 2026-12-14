# Wuxi Fig · 吾析绘图

Draw software and business diagrams with a Python script you can rerun. Start with one of eight layouts, adapt the labels and relationships, and keep the source beside your diagram. The Agent skill and examples are in Chinese.

![A six-step job retry sequence](skills/wuxi-fig/references/state.gif)

## First diagram

From the extracted directory, using Python 3.9+:

```sh
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg
python3 skills/wuxi-fig/scripts/draw_example.py interaction check-in.svg --style tech
```

Open the SVG in a browser. SVG output uses the Python standard library. Try `architecture`, `context`, `topology`, `entity`, `journey`, `interaction`, `sequence` or `state`. Choose `academic`, `handdrawn`, `anime` or `tech`. See [the examples](skills/wuxi-fig/scripts/draw_example.py) and [skill guide](skills/wuxi-fig/SKILL.md).

![Four renderings of the same state chart](skills/wuxi-fig/references/styles.png)

## PNG, JPEG and animation

Install Pillow in your Python environment. Provide either `rsvg-convert` on PATH or Chrome/Chromium. The exporter prefers librsvg. On macOS we tested Chrome and Pillow. Linux, Windows and the librsvg backend still need verification. For Chinese labels use a CJK font such as Noto Sans CJK SC.

```sh
python3 skills/wuxi-fig/scripts/export_diagram.py retry.svg -o retry.png --scale 2
python3 skills/wuxi-fig/scripts/draw_example.py sequence query.jpg
python3 skills/wuxi-fig/scripts/draw_example.py state retry.gif --style anime --duration 900 --loop 0
```

Use only trusted, self-contained UTF-8 SVG with explicit pixel dimensions, presentation attributes and local fragment references. No DTDs, scripts, linked resources or style sheets. Maximum 4 MiB per frame, 16 MiB of input, 120 frames, 8192 pixels per side after scaling, 16 million pixels per frame and 32 million pixels overall. Pick a new output name to keep your old image.

## Install for a project

Preview the contents of `skills/wuxi-fig/` and check whether the destination already exists. Copy the **whole directory** to `.agents/skills/wuxi-fig/` under your project if your agent reads project skills there. Reopen the project and ask it to draw a retry state chart. For updates, compare both directories and back up local edits before replacing the skill. To uninstall, remove only the copy you installed. Keep your diagram sources and outputs.

## 中文快速使用

在解包目录运行上面的命令即可生成图。也可以把完整的 `skills/wuxi-fig/` 复制到项目的 `.agents/skills/` 下，再让支持该目录的客户端“用 wuxi-fig 画一张任务失败重试状态图”。[中文技能说明](skills/wuxi-fig/SKILL.md)包含自定义图源、导出与审图方法。更新前对比并备份本地改动，卸载时仅移除安装的技能目录。

## Privacy and testing

The scripts read local input, write your chosen output and use temporary files for rendering. The Chrome path uses a separate temporary profile. The scripts include no analytics or hosted drawing API. Your AI client, browser, renderer and model provider have their own data handling. These limits do not isolate hostile inputs. See [security reporting](SECURITY.md).

Run `python3 -m unittest discover -s tests`. Set `WUXI_BITMAPS=1` to test bitmap output with the optional dependencies.

The [skill license](skills/wuxi-fig/LICENSE) travels with the directory. Keep it with any copies you distribute.

Third-party names and trademarks belong to their respective owners. References to tools, platforms, frameworks and methods describe compatibility or acknowledge sources. They imply no affiliation or endorsement.

Maintained by harry.ran · [MIT](LICENSE) · [Contact](mailto:cchr01@proton.me)
