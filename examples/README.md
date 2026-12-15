# Drawing from an example

[Home](../README.md) · [简体中文](README.zh-CN.md)

Run these commands from the repository root. If you installed the skill in your project, replace `skills/` with `.agents/skills/`. SVG needs only Python 3.9 or later.

```sh
python3 skills/wuxi-fig/scripts/draw_example.py interaction check-in.svg --lang en
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg --lang en --style tech --frames-dir frames
```

The first command draws the check-in diagram below. The second saves the retry diagram and six numbered SVG frames. Omit `--lang en` for Chinese. Choose a [style](../skills/wuxi-fig/references/styles.png) with `--style academic` (default), `handdrawn`, `anime` or `tech`.

![The first scan admits the customer. A second scan retrieves the previous check-in.](../images/interaction.en.svg)

| Example | What it shows |
| --- | --- |
| `interaction` | How the customer, staff and service handle a second scan |
| `state` | How a failed job returns to the queue |
| `sequence` | Which messages the search page, service and index exchange |
| `architecture` | Where search and indexing share data |
| `topology` | How the office network connects to the ISP |
| `context` | Who owns the booking and who sends the notification |
| `journey` | What a reader can do if a library pickup notice never arrives |
| `entity` | How many check-ins a booking can have |

To draw your own case, copy the layout function from [draw_example.py](../skills/wuxi-fig/scripts/draw_example.py) or [scenario_layouts.py](../skills/wuxi-fig/scripts/scenario_layouts.py). Keep your script alongside the SVG. When a label gets longer, check the spacing and adjust the coordinates in the script.

## Export an animation or a bitmap

Install Pillow and either `rsvg-convert` or Chrome/Chromium locally. Check that your system has fonts for the language you chose. The built-in animations are `state`, `sequence` and `interaction`.

```sh
python3 skills/wuxi-fig/scripts/draw_example.py state retry.gif --lang en --duration 1200 --loop 0
python3 skills/wuxi-fig/scripts/export_diagram.py check-in.svg -o check-in.png --scale 2
python3 skills/wuxi-fig/scripts/export_diagram.py frames/*.svg -o steps.gif
```

The first GIF loops every six frames, with 1.2 seconds per frame. The last command plays the supplied frames once, in argument order. Use a fresh directory for each set of frames. For JPEG, change the PNG filename to `check-in.jpg`.

Render only trusted, self-contained static SVGs with explicit pixel dimensions. Choose a new filename to preserve an existing image. The exporter accepts up to 120 frames, 4 MiB per SVG and 16 MiB total. At the chosen scale, each side must fit within 8,192 pixels. The limits are 16 million pixels per frame and 32 million per export.

## Choosing a tool

| What will change? | A good fit |
| --- | --- |
| A branch in a workflow or the steps in an animation | Wuxi Fig gives you control over coordinates and frames in Python |
| A short sequence in Markdown | [Mermaid](https://github.com/mermaid-js/mermaid) |
| Dependencies that need automatic layout as the graph changes | [Graphviz](https://graphviz.org/) or [D2](https://github.com/d2lang/d2) |
| A shared sketch or a diagram teammates will edit by dragging shapes | [Excalidraw](https://github.com/excalidraw/excalidraw) or [draw.io](https://www.drawio.com/) |

## Installation and data handling

With a downloaded copy, you can install offline by copying the entire `skills/wuxi-fig` directory into your project's `.agents/skills/`. Check for an existing copy and back up edits before updating. Keep your own scripts outside that directory so you can remove the skill separately. Preserve the [MIT license](../LICENSE) when redistributing it.

The README sets `DO_NOT_TRACK=1` to disable install event telemetry in `skills@1.5.21`. Installing by repository name can still contact npm and GitHub. The CLI also sends the public repository and skill names to `add-skill.vercel.sh/audit` to retrieve an audit report.

The drawing scripts run locally without analytics. Chrome uses a temporary profile. What an agent sends to its model provider depends on the client.

Run `python3 -B -m unittest discover -s tests` in the repository. Add `WUXI_BITMAPS=1` to test image export. We checked bitmap output on macOS with Chrome and Pillow. Other platforms and the librsvg renderer have not been tested here.
