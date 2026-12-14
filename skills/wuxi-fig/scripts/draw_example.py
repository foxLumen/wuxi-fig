#!/usr/bin/env python3
# version: 1.2.2
# author: harry.ran
"""生成可改写的软件、用户和业务场景图。"""

import argparse
from pathlib import Path

from scenario_layouts import INTERACTION_STEPS, context, entity, interaction, journey, topology
from svgkit import (
    C_BAD, C_HI, C_LINE, C_OK, C_PILL, C_REF, C_SUB, C_TERM, C_TEXT, STYLES,
    CheckedSVG, box, lifelines, msg, self_note, title,
)


def architecture(style="academic"):
    drawing = CheckedSVG(680, 374, "文档检索的读写路径", style=style)
    title(drawing, drawing.title)
    drawing.lane(26, 62, 628, 116, "在线查询")
    drawing.lane(26, 224, 628, 116, "离线索引")
    box(drawing, 66, 104, 152, 48, "检索界面")
    box(drawing, 440, 104, 162, 48, "查询服务")
    box(drawing, 66, 269, 152, 48, "索引构建器")
    drawing.store(440, 269, 162, 48, "文档索引")
    drawing.arrow([(218, 128), (440, 128)], label="提交查询")
    drawing.arrow([(218, 293), (440, 293)], label="写入索引")
    drawing.arrow([(521, 152), (521, 269)], label="读取索引", label_dx=40, label_dy=0)
    return drawing


# 每项给出当前状态、刚刚发生的迁移及其图注。
TRACE = (
    ("待执行", None, "任务进入队列，等待领取。"),
    ("执行中", "领取", "执行器首次领取任务。"),
    ("待重试", "暂时失败", "首次执行遇到暂时错误，进入等待期。"),
    ("待执行", "到时异步入队", "等待期结束，任务异步返回队列。"),
    ("执行中", "领取", "执行器再次领取同一任务。"),
    ("已完成", "成功", "本次执行成功，任务进入终态。"),
)


def state(style="academic", step=None):
    drawing = CheckedSVG(680, 294, "任务状态与重试", style=style)
    title(drawing, drawing.title)
    nodes = (
        ("待执行", 115, 100, C_TEXT), ("执行中", 340, 100, C_TEXT),
        ("已完成", 565, 100, C_OK), ("待重试", 340, 207, C_BAD),
    )
    active, incoming, caption = TRACE[step] if step is not None else (None, None, None)
    for label, x, y, color in nodes:
        highlighted = label == active
        fill = C_TERM if label == "已完成" else C_PILL
        drawing.pill(x, y, label, w=124, h=42, stroke=color,
                     fill=C_HI if highlighted and fill != C_TERM else fill,
                     sw=3.2 if highlighted else 1.2)

    edges = (
        ("领取", [(177, 100), (278, 100)], C_LINE, {}),
        ("成功", [(402, 100), (503, 100)], C_OK, {}),
        ("暂时失败", [(340, 121), (340, 186)], C_BAD, {"label_dx": 49, "label_dy": 0}),
        ("到时异步入队", [(278, 207), (115, 207), (115, 121)], C_REF,
         {"dash": "6 4", "label_pos": .32}),
    )
    for label, points, color, options in edges:
        drawing.arrow(points, color, label, sw=3.2 if label == incoming else 1.5, **options)
    if caption:
        drawing.text(26, 265, f"{step+1} / {len(TRACE)}   {caption}", size=14, anchor="start")
    else:
        drawing.text(26, 265, "虚线表示异步重新入队；双边线标出终态。", size=13, fill=C_SUB, anchor="start")
    return drawing


QUERY_STEPS = ("界面向查询服务提交查询。", "查询服务读取文档索引。", "索引返回匹配文档。",
               "查询服务在本地整理结果。", "界面收到查询结果。")


def sequence(style="academic", step=None):
    drawing = CheckedSVG(680, 364, "一次查询的消息顺序", style=style)
    title(drawing, drawing.title)
    client, service, index = 108, 340, 572
    lifelines(drawing, ["检索界面", "查询服务", "文档索引"], [client, service, index], 62, 316)
    messages = [(0, client, service, 144, "提交查询"), (1, service, index, 185, "读取索引"),
                (2, index, service, 224, "返回匹配文档"), (4, service, client, 298, "返回查询结果")]
    for number, sender, receiver, y, action in messages:
        msg(drawing, sender, receiver, y, action, color=C_REF if step == number else C_LINE,
            sw=3.2 if step == number else 1.6)
    self_note(drawing, service, 254, "整理结果", color=C_REF if step == 3 else C_TEXT,
              fill=C_HI if step == 3 else C_PILL)
    if step is not None:
        drawing.text(26, 340, f"{step+1} / {len(QUERY_STEPS)}   {QUERY_STEPS[step]}", size=14, anchor="start")
    return drawing


STORYBOARDS = {
    "state": (state, TRACE),
    "sequence": (sequence, QUERY_STEPS),
    "interaction": (interaction, INTERACTION_STEPS),
}


def save_frames(layout, directory, style):
    draw, steps = STORYBOARDS[layout]
    return [
        draw(style, step=index).save(directory / f"{index+1:02}.svg")
        for index in range(len(steps))
    ]


def main():
    from subprocess import TimeoutExpired
    from tempfile import TemporaryDirectory

    layouts = {
        "architecture": architecture, "topology": topology, "context": context,
        "interaction": interaction, "journey": journey, "entity": entity,
        "sequence": sequence, "state": state,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", choices=layouts, help="示例布局")
    parser.add_argument("output", type=Path, help="输出 .svg、.png、.jpg、.jpeg 或 .gif")
    parser.add_argument("--style", choices=STYLES, default="academic", help="绘图风格")
    parser.add_argument("--frames-dir", type=Path, help="额外保存内置动画的 SVG 帧")
    parser.add_argument("--scale", type=float, help="位图像素倍率（默认 1）")
    parser.add_argument("--duration", type=int, help="GIF 每帧毫秒数（默认 900）")
    parser.add_argument("--loop", type=int, help="GIF 额外重复次数（默认播放一遍，0 表示无限循环）")
    args = parser.parse_args()
    suffix = args.output.suffix.lower()
    if suffix not in (".svg", ".png", ".jpg", ".jpeg", ".gif"):
        parser.error("支持 SVG、PNG、JPG/JPEG 和 GIF 扩展名")
    if args.layout not in STORYBOARDS and (args.frames_dir or suffix == ".gif"):
        parser.error("内置动画支持 state、sequence 和 interaction；自定义图可用 export_diagram.py 合成 SVG 帧")
    if suffix != ".gif" and (args.duration is not None or args.loop is not None):
        parser.error("--duration 和 --loop 仅用于 GIF")
    if suffix == ".svg" and args.scale is not None:
        parser.error("--scale 仅用于位图像素尺寸；SVG 保留矢量画布")
    try:
        if suffix == ".svg":
            layouts[args.layout](args.style).save(args.output)
            if args.frames_dir:
                save_frames(args.layout, args.frames_dir, args.style)
            return

        from export_diagram import export_diagram

        with TemporaryDirectory() as directory:
            scratch = Path(directory)
            if suffix == ".gif":
                sources = save_frames(args.layout, args.frames_dir or scratch, args.style)
            else:
                sources = [layouts[args.layout](args.style).save(scratch / "figure.svg")]
                if args.frames_dir:
                    save_frames(args.layout, args.frames_dir, args.style)
            export_diagram(sources, args.output,
                           scale=args.scale if args.scale is not None else 1,
                           duration=args.duration if args.duration is not None else 900,
                           loop=args.loop)
    except (OSError, ValueError, TimeoutExpired) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
