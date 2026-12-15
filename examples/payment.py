#!/usr/bin/env python3
# version: 1.3.2
# author: harry.ran
"""Two views of a fictional payment timeout. All labels and events are local."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/wuxi-fig/scripts"))
from scenario_layouts import labels
from svgkit import C_BAD, C_HI, C_LINE, C_OK, C_SUB, C_TEXT, C_WARN, CheckedSVG, title


def checkout(lang):
    """Show what the customer knows, separately from what the provider recorded."""
    t = labels(lang)
    s = CheckedSVG(710, 206, t("页面超时时，第一笔扣款已经成功", "The charge succeeds before the page times out"))
    title(s, s.title)
    for x, action, state, count in (
        (190, t("首次点支付", "Tap Pay"), t("支付中", "Processing"), "0"),
        (394, t("页面超时", "Page times out"), t("结果待确认", "Pending"), "1"),
        (598, t("再次点支付", "Tap Pay again"), t("已支付", "Paid"), "1"),
    ):
        s.text(x, 70, action, size=15)
        s.pill(x, 113, state, w=146, h=38)
        s.text(x, 171, count, size=18, weight="bold")
    for x in (190, 394):
        s.arrow([(x+73, 113), (x+131, 113)])
    s.text(21, 113, t("页面显示", "Checkout"), size=14, anchor="start", fill=C_SUB)
    s.text(21, 171, t("累计扣款笔数", "Charges"), size=14, anchor="start", fill=C_SUB)
    return s


# The arrow shows the intended direction. The cross marks a reply lost in transit.
EVENTS = (
    (0, 1, "首次点支付", "Tap Pay"),
    (1, 2, "发起扣款 P-42", "Charge P-42"),
    (2, None, "扣款成功，回执途中丢失", "Charge succeeded, reply lost"),
    (0, 1, "超时后再次点支付", "Tap again after timeout"),
    (1, 2, "查询原支付单 P-42", "Check status of P-42"),
    (2, 1, "P-42 已支付", "P-42 is paid"),
    (1, 0, "显示已支付", "Show paid"),
)


def sequence(lang, step=None):
    t = labels(lang)
    s = CheckedSVG(710, 404, t("点两次支付，只扣一次款", "Two taps on Pay, one charge"))
    title(s, s.title)
    xs = (86, 355, 624)
    for x, actor in zip(xs, (t("收银台", "Checkout"), t("商户服务", "Merchant"), t("支付渠道", "Provider"))):
        s.text(x, 66, actor, size=16, weight="bold")
        s.line([(x, 86), (x, 353)], "#a4acb7", dash="4 4", sw=1)
    for i, (sender, receiver, zh, en) in enumerate(EVENTS):
        y = 111+i*39
        active = i == step
        if active:
            s.rect(16, y-25, 678, 34, C_WARN if receiver is None else C_HI, "none")
        x1 = xs[sender]
        x2 = xs[receiver] if receiver is not None else xs[1]
        color = C_BAD if receiver is None else C_OK if i >= 4 else C_LINE
        label_y = y-16 if receiver is None else y-13
        s.text((x1+x2)/2, label_y, t(zh, en), size=15, fill=color, weight="bold" if active else "normal")
        if receiver is None:
            s.arrow([(x1, y), (x2, y)], color, dash="6 4", sw=2.6 if active else 1.8)
            mid = (x1+x2)/2
            paper = s.color(C_WARN) if active else s.theme.paper
            s.parts.append(f'<circle cx="{mid}" cy="{y}" r="9.5" fill="{paper}"/>')
            s.parts.append(f'<path d="M {mid-5} {y-5} l 10 10 m 0 -10 l -10 10" '
                           f'fill="none" stroke="{s.color(color)}" stroke-width="2.5" stroke-linecap="round"/>')
        else:
            s.arrow([(x1, y), (x2, y)], color, dash="6 4" if i >= 5 else None, sw=2.6 if active else 1.6)
    s.text(23, 379, t("第二次点击查的是 P-42 的结果，没有发起新扣款。",
                       "The second tap checks P-42 without requesting another charge."),
           anchor="start", size=14, fill=C_TEXT)
    if step is not None:
        s.text(686, 379, f"{step+1} / {len(EVENTS)}", size=13, anchor="end", fill=C_SUB)
    return s


def animate(output, lang):
    from export_diagram import export_diagram
    with TemporaryDirectory() as tmp:
        frames = [sequence(lang, i).save(Path(tmp) / f"{i:02}.svg") for i in range(len(EVENTS))]
        export_diagram(frames, output, duration=1200, loop=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=("checkout", "sequence"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--lang", choices=("zh-CN", "en"), default="zh-CN")
    args = parser.parse_args()
    if args.output.suffix == ".svg":
        draw = checkout if args.view == "checkout" else sequence
        draw(args.lang).save(args.output)
    elif args.view == "sequence" and args.output.suffix == ".gif":
        animate(args.output, args.lang)
    else:
        parser.error("Use .svg for either view or .gif for sequence.")
