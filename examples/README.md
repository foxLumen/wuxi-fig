# What happens when checkout times out?

[Home](../README.md) · [简体中文](README.zh-CN.md)

The provider charges the customer, but the merchant never receives the reply. The customer taps Pay again after the page times out. Both diagrams show the same fictional transaction.

**For a product review.** The screen still says “Pending” when the provider has already recorded a charge. The second tap changes the display to “Paid.” The charge count stays at one.

![The screen goes from Processing to Pending to Paid. The charge count goes from zero to one and stays there.](../images/checkout.en.svg)

**For an engineering review.** Follow the lost response, then look at the request after the second tap. Both requests refer to payment `P-42`. Only the first asks for a charge.

![The first payment succeeds, but the reply is lost. The second tap queries its status.](../images/payment.en.svg)

[payment.py](payment.py) draws both views and the README animation. Run these commands from the downloaded repository root with Python 3.9 or later. Omit `--lang en` for Chinese.

```sh
python3 examples/payment.py checkout checkout.svg --lang en
python3 examples/payment.py sequence payment.svg --lang en
```

What if the provider still has no result? Confirm what the page should show, then ask your agent to add that branch to the script and redraw both views.

## One diagram in four styles

Compare the same job retry in four styles. All eight built-in examples accept `--style` through `draw_example.py`. The separate payment script, `payment.py`, has no style flag.

![The academic, hand-drawn, comic and blueprint styles show the same transition from Running to Retry delay.](../skills/wuxi-fig/references/styles.en.svg)

Run this loop from the repository root to save four SVGs. If you installed only the skill, replace `skills/` with `.agents/skills/` in the commands below.

```sh
for style in academic handdrawn anime tech; do
  python3 skills/wuxi-fig/scripts/draw_example.py state "retry-$style.svg" --lang en --style "$style"
done
```

Academic (`academic`, the default) uses fine lines for technical documents. Hand-drawn (`handdrawn`) works well for whiteboard discussions. Comic (`anime`) draws attention to the error with a speech bubble. Blueprint (`tech`) uses light lines on a dark grid to show system connections.

## Eight built-in examples

```sh
python3 skills/wuxi-fig/scripts/draw_example.py interaction check-in.svg --lang en
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg --lang en --style tech --frames-dir frames
```

The first command draws the [check-in diagram](../images/interaction.en.svg). The second saves the retry diagram and six numbered SVG frames.

| Example | What it shows |
| --- | --- |
| `interaction` | How the customer, staff and service handle a second scan |
| `state` | How a failed job returns to the queue |
| `sequence` | Which messages the search page, service and index exchange |
| `architecture` | Where search and indexing share data |
| `topology` | How the office network connects to the ISP |
| `context` | Who keeps the booking pass and who sends the notification |
| `journey` | What a reader can do if a library pickup notice never arrives |
| `entity` | How many check-ins a booking can have |

To draw your own case, copy the layout function from [draw_example.py](../skills/wuxi-fig/scripts/draw_example.py) or [scenario_layouts.py](../skills/wuxi-fig/scripts/scenario_layouts.py). Keep your script alongside the SVG. When a label gets longer, check the spacing and adjust the coordinates in the script.

## Export an animation or a bitmap

Install Pillow and either `rsvg-convert` or Chrome/Chromium locally. Check that your system has fonts for the language you chose. The built-in animations are `state`, `sequence` and `interaction`.

```sh
python3 examples/payment.py sequence payment.gif --lang en
python3 skills/wuxi-fig/scripts/export_diagram.py payment.svg -o payment.png --scale 2
python3 skills/wuxi-fig/scripts/export_diagram.py frames/*.svg -o steps.gif
```

The first command redraws the README animation. It loops through seven frames at 1.2 seconds per frame. The last command plays the supplied frames once, in argument order. Use a fresh directory for each set of frames. For JPEG, change the PNG filename to `payment.jpg`.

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
