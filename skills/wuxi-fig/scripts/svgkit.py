#!/usr/bin/env python3
# version: 1.3.1
# author: harry.ran
"""技术文档的 SVG 绘图组件，提供状态节点、分层泳道、时序消息和布局检查。"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape as esc, quoteattr

FONT = "PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, Helvetica Neue, Arial, sans-serif"

C_TEXT = "#1f1f1f"         # 正文
C_SUB = "#5a5f6a"          # 说明文字
C_LINE = "#555a63"         # 普通连线
C_OK = "#1f7a4d"           # 成功路径
C_BAD = "#b3261e"          # 失败 / 拒绝 / 到期路径
C_REF = "#5b3fa0"          # 旁路、回流、引用
C_LANE = "#f4f5f8"         # 分区底色
C_LANE_STROKE = "#d3d6de"  # 分区边框
C_PILL = "#ffffff"
C_TERM = "#e9eaef"         # 终态底色
C_HI = "#e6f4ec"           # 强调底色（推荐方案、成功终点）
C_WARN = "#fdf1e6"         # 提醒底色（风险、待定）


@dataclass(frozen=True)
class Theme:
    paper: str
    font: str
    heading: str
    colors: dict


def _palette(ink, secondary, line, success, failure, reference, band, rule, node, terminal, emphasis, warning):
    return dict(zip(
        (C_TEXT, C_SUB, C_LINE, C_OK, C_BAD, C_REF, C_LANE, C_LANE_STROKE, C_PILL, C_TERM, C_HI, C_WARN),
        (ink, secondary, line, success, failure, reference, band, rule, node, terminal, emphasis, warning),
    ))


SERIF = "Songti SC, STSong, Noto Serif CJK SC, Georgia, serif"
BRUSH = "Kaiti SC, STKaiti, KaiTi, PingFang SC, sans-serif"
MONO = "SFMono-Regular, Menlo, Consolas, PingFang SC, monospace"

STYLES = {
    "academic": Theme("#ffffff", FONT, SERIF, _palette(
        "#181c20", "#4b525a", "#2f363e", "#1f5a4c", "#8c3a36", "#554878",
        "#ffffff", "#aeb6bf", "#ffffff", "#eff1f3", "#ebf3f0", "#f9f1e7")),
    "handdrawn": Theme("#fffaf0", BRUSH, BRUSH, _palette(
        "#34342f", "#625c50", "#515249", "#356050", "#9a412e", "#3f5983",
        "#fbf6e9", "#c3b49d", "#fffdf5", "#f4edd5", "#e5efdb", "#f8e4cc")),
    "anime": Theme("#fffdf8", FONT, "Hiragino Sans GB, PingFang SC, Arial Black, sans-serif", _palette(
        "#241d32", "#554761", "#342842", "#205e55", "#a62756", "#58429b",
        "#fff6ef", "#baa7b6", "#fffdf9", "#f2e8ff", "#ffed91", "#ffdfda")),
    "tech": Theme("#0f1b29", FONT, FONT, _palette(
        "#edf2f7", "#9fb3c8", "#8ea8c3", "#6ee7b7", "#fca5a5", "#93c5fd",
        "#142334", "#334c66", "#142334", "#1b3047", "#183c3a", "#3f2b27")),
}


def _pen_path(points):
    """保持端点固定，在每段内施加小幅、可复现的法向弯曲。"""
    (x, y), *remaining = points
    parts = [f"M {x} {y}"]
    for end_x, end_y in remaining:
        dx, dy = end_x - x, end_y - y
        length = math.hypot(dx, dy)
        if length:
            bend = min(5.2, length * 0.036) * math.sin(x * 0.11 + end_y * 0.17 + 1.2)
            nx, ny = -dy * bend / length, dx * bend / length
            parts.append(f"C {x + dx*.33 + nx:.2f} {y + dy*.33 + ny:.2f} "
                         f"{x + dx*.67 - nx:.2f} {y + dy*.67 - ny:.2f} {end_x} {end_y}")
        x, y = end_x, end_y
    return " ".join(parts)





def text_width(s, size):
    """Estimate the advance of the widest line in the diagram's sans-serif font."""
    import unicodedata

    longest = advance = 0.0
    for char in str(s):
        if char == "\n":
            longest = max(longest, advance)
            advance = 0.0
        elif unicodedata.category(char) in {"Mn", "Me", "Cf"}:
            continue
        elif unicodedata.east_asian_width(char) in {"F", "W"}:
            advance += 1.0
        elif char in "ilI.,:;'!| `":
            advance += 0.29
        elif char in "mwMW@%":
            advance += 0.83
        elif char.isupper():
            advance += 0.65
        else:
            advance += 0.55
    return max(advance, longest) * size


def polyline_point(points, fraction):
    """Return a point at a fraction of the total arc length."""
    from math import hypot

    points = list(points)
    if not points:
        return (0, 0)
    edges = list(zip(points, points[1:]))
    lengths = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in edges]
    remaining = min(1.0, max(0.0, fraction)) * sum(lengths)
    for (a, b), length in zip(edges, lengths):
        if length and remaining <= length:
            t = remaining / length
            return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        remaining -= length
    return points[-1]


def _inside_box_along_segment(a, b, bounds):
    # Intersect the segment's parameter interval with both open coordinate ranges.
    lo, hi = 0.0, 1.0
    x, y, w, h = bounds
    for start, end, near, far in (
        (a[0], b[0], x + 2, x + w - 2),
        (a[1], b[1], y + 2, y + h - 2),
    ):
        if near >= far:
            return False
        if start == end:
            if not near < start < far:
                return False
        else:
            t0, t1 = sorted(((near - start) / (end - start), (far - start) / (end - start)))
            lo, hi = max(lo, t0), min(hi, t1)
            if lo >= hi:
                return False
    return True


def crossing_warnings(boxes, segments):
    for a, b in segments:
        if a == b:
            continue
        if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:
            yield f"连线 {a} → {b} 含非正交线段"
        for bounds in boxes:
            if _inside_box_along_segment(a, b, bounds):
                yield f"连线 {a} → {b} 穿过节点 {bounds} 内部"


class SVG:
    def __init__(self, w: int, h: int, title: str, style="academic"):
        self.w, self.h = w, h
        self.parts: list[str] = []
        self.title = title
        self.warnings: list[str] = []
        if style not in STYLES:
            raise ValueError(f"未知绘图风格 {style!r}，可选 {', '.join(STYLES)}")
        self.style, self.theme = style, STYLES[style]
        self._markers = {}

    def color(self, value):
        return self.theme.colors.get(value, value)

    def check(self, what, x, y, w, h):
        """记录越界问题，save() 时打印。"""
        if x < 0 or y < 0 or x + w > self.w + 0.5 or y + h > self.h + 0.5:
            self.warnings.append(f"越出画布：{what} ({x:.0f},{y:.0f},{w:.0f},{h:.0f})")

    def rect(self, x, y, w, h, fill, stroke, rx=0, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        ink, surface = self.color(stroke), self.color(fill)
        frame = stroke not in ("none", C_LANE_STROKE)
        attrs = f'fill="{surface}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"{d}'
        if self.style == "handdrawn" and stroke != "none":
            outline = _pen_path([(x-1, y+1), (x+w-1, y-1), (x+w+1, y+h-1), (x+1, y+h+1), (x-1, y+1)]) + " Z"
            self.parts.append(f'<path d="{outline}" {attrs}/>')
            if frame and not dash:
                seam = _pen_path([(x+w*.58, y-2), (x+w+2, y+1), (x+w+2, y+h+2), (x+w*.21, y+h+3)])
                self.parts.append(f'<path d="{seam}" fill="none" stroke="{ink}" stroke-opacity=".68" stroke-width=".75"/>')
        elif self.style == "anime" and frame:
            self.parts.append(f'<rect x="{x+3}" y="{y+4}" width="{w}" height="{h}" fill="url(#screen)"/>')
            self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {attrs} '
                              f'style="stroke-width:{max(2, sw)}"/>')
        else:
            if self.style == "academic":
                radius = min(rx, 1.5)
            elif self.style == "tech":
                radius = min(rx, 2)
            else:
                radius = min(rx, 2.5)
            self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" {attrs}/>')

    def text(self, x, y, s, size=13, anchor="middle", weight="normal", fill=C_TEXT, italic=False, font=None):
        st = ' font-style="italic"' if italic else ""
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{self.color(fill)}" font-family={quoteattr(font or self.theme.font)} dominant-baseline="middle"{st}>{esc(s)}</text>'
        )

    def lane(self, x, y, w, h, title, sub=""):
        if self.style == "academic":
            self.parts.append(f'<path d="M{x} {y} h{w}" stroke="{self.color(C_LANE_STROKE)}" stroke-width=".8"/>')
        else:
            self.rect(x, y, w, h, C_LANE, C_LANE_STROKE, rx=3, sw=0.9)
        self.text(x + 14, y + 20, title, size=14, anchor="start", weight="bold")
        if sub:
            self.text(x + 14, y + 40, sub, size=11.5, anchor="start", fill=C_SUB)

    def pill(self, cx, cy, label, w=150, h=34, fill=C_PILL, stroke=C_TEXT, sub=None, sw=1.2):
        x, y = cx-w/2, cy-h/2
        if self.style == "handdrawn":
            # 白板上的状态圈。中心和四个布线锚点固定，两端曲线略有笔压差。
            outline = (f"M {x} {cy} C {x-1} {y+h*.16} {cx-w*.31} {y-1} {cx} {y} "
                       f"S {x+w+2} {y+h*.15} {x+w} {cy} "
                       f"S {cx+w*.30} {y+h+1} {cx} {y+h} S {x-2} {cy+h*.32} {x} {cy} Z")
            ink = self.color(stroke)
            self.parts.append(f'<path d="{outline}" fill="{self.color(fill)}" stroke="{ink}" stroke-width="{sw+.2}"/>')
            second = f"M {cx-w*.29} {y+h*.92} Q {cx+w*.18} {y+h+9} {x+w*.91} {cy+h*.31}"
            self.parts.append(f'<path d="{second}" fill="none" stroke="{ink}" stroke-opacity=".72" stroke-width=".85"/>')
            self._record_box(x, y, w, h)
        elif self.style == "anime":
            # 倾斜画格加网点阴面；所有连接锚点仍在四边中点。
            outline = f"M{x+7} {y} H{x+w} V{cy} L{x+w-6} {y+h} H{x} V{cy} Z"
            self.parts.append(f'<path d="{outline}" transform="translate(3 4)" fill="{self.color(C_TEXT)}"/>')
            self.parts.append(f'<path d="{outline}" fill="{self.color(fill)}" stroke="{self.color(stroke)}" '
                              f'stroke-width="{max(sw, 2.3)}"/>')
            tone = f"M{x+8} {y+2} h14 l-13 {h-4} h-7 v{-h/2+2} Z"
            self.parts.append(f'<path d="{tone}" fill="url(#screen)"/>')
            self._record_box(x, y, w, h)
        else:
            self.rect(x, y, w, h, fill, stroke, rx=min(h / 2, 8), sw=sw)
        if self.style == "handdrawn" and (stroke == C_BAD or fill in (C_HI, C_TERM)):
            # 手工短排线依附节点边缘，中心留给文字。
            marks = " ".join(f"M{x+12+i*3.5:.1f} {cy+7+i:.1f} l5 -7" for i in range(4))
            self.parts.append(f'<path d="{marks}" fill="none" stroke="{self.color(stroke)}" stroke-width=".85"/>')
        self.check(f"状态「{label}」", x, y, w, h)
        if fill == C_TERM:
            # 终态的双边线在黑白印刷中也能辨认。
            edge = (f"M {x+w*.79} {y+h*.14} Q {x+w*1.13} {cy} {x+w*.79} {y+h*.86}"
                    if self.style == "handdrawn" else f"M {x+w-6} {y+7} v {h-14}")
            self.parts.append(f'<path d="{edge}" fill="none" '
                              f'stroke="{self.color(stroke)}" stroke-width="1.5"/>')
        if sub:
            self.text(cx, cy - 6, label, size=13, weight="bold")
            self.text(cx, cy + 9, sub, size=10.5, fill=C_SUB)
        else:
            self.text(cx, cy, label, size=13, weight="bold")

    def _record_box(self, x, y, w, h):
        """派生类可登记非矩形节点的包围盒。"""

    def store(self, x, y, w, h, label):
        """带椭圆顶面的持久化存储，锚点与矩形节点兼容。"""
        lip = min(8, h*.18)
        left, right, top, bottom = x, x+w, y+lip, y+h-lip
        shape = (f"M {left} {top} a {w/2} {lip} 0 0 1 {w} 0 V {bottom} "
                 f"a {w/2} {lip} 0 0 1 {-w} 0 Z")
        ink = self.color(C_TEXT)
        self.parts.append(f'<path d="{shape}" fill="{self.color(C_PILL)}" stroke="{ink}" stroke-width="1.2"/>')
        self.parts.append(f'<path d="M {left} {top} A {w/2} {lip} 0 0 0 {right} {top}" '
                          f'fill="none" stroke="{ink}" stroke-width="1.2"/>')
        self._record_box(x, y, w, h)
        self.check(f"存储「{label}」", x, y, w, h)
        self.text(x+w/2, y+h/2+lip/2, label, size=13, weight="bold")

    def label(self, x, y, s, size=11.5, color=C_TEXT, anchor="middle"):
        w = text_width(s, size) + 8
        if anchor == "middle":
            rx = x - w / 2
        elif anchor == "start":
            rx = x - 4
        else:
            rx = x - w + 4
        if self.style == "anime" and color == C_BAD:
            # 突发事件用锯齿状漫画对白框标示，尖角置于文字边界外。
            left, right = rx-7, rx+w+7
            burst = (f"M {left} {y-4} l -3 -8 12 2 4 -5 8 4 L {right-13} {y-13} "
                     f"l 6 4 8 -2 -2 8 5 4 -6 5 2 7 -12 -2 -6 4 -8 -4 "
                     f"L {left+4} {y+12} l 1 -6 -10 2 6 -8 Z")
            self.parts.append(f'<path d="{burst}" fill="#fff0b0" stroke="{self.color(C_BAD)}" '
                              'stroke-width="1.7" stroke-linejoin="round"/>')
            self.text(x, y, s, size=size, anchor=anchor, fill=color, weight="bold")
        else:
            self.rect(rx, y - size * 0.75, w, size * 1.5, self.theme.paper, "none", rx=3)
            self.text(x, y, s, size=size, anchor=anchor, fill=color)
            if self.style == "handdrawn" and color == C_BAD:
                underline = f"M {rx+1} {y+9} q {w*.45} 2 {w-3} -1 m {-w*.65} 4 l {w*.48} -1"
                self.parts.append(f'<path d="{underline}" fill="none" stroke="{self.color(C_BAD)}" stroke-width="1"/>')

    def arrow(self, pts, color=C_LINE, label=None, label_pos=0.5, label_dy=-10, dash=None, sw=1.6, label_anchor="middle", label_dx=0):
        self._stroke_path(self._line_path(pts), color, dash, sw, arrow=True)
        if self.style == "tech":
            port_x, port_y = pts[0]
            self.parts.append(f'<circle cx="{port_x}" cy="{port_y}" r="2" fill="{self.theme.paper}" '
                              f'stroke="{self.color(color)}" stroke-width="1"/>')
        if label:
            lx, ly = polyline_point(pts, label_pos)
            self.label(lx + label_dx, ly + label_dy, label, color=color if color != C_LINE else C_TEXT, anchor=label_anchor)

    def line(self, pts, color=C_LINE, dash=None, sw=1.6):
        """不带箭头的折线，用于汇合到同一点的分支。"""
        self._stroke_path(self._line_path(pts), color, dash, sw)

    def _line_path(self, pts):
        if self.style == "handdrawn":
            return _pen_path(pts)
        return "M " + " L ".join(f"{x} {y}" for x, y in pts)

    def _stroke_path(self, path, color, dash, sw, arrow=False):
        color = self.color(color)
        marker = ""
        if arrow:
            key = self._markers.setdefault(color, f"m{len(self._markers)}")
            marker = f' marker-end="url(#{key})"'
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{sw}" '
                          f'stroke-linejoin="round"{d}{marker}/>')

    def merge(self, srcs, junction_x, dst, color=C_LINE):
        """多条分支先汇到 junction_x，再用一个箭头进入 dst。srcs: [(x, y)]，dst: (x, y)。"""
        jy = dst[1]
        for x, y in srcs:
            self.line([(x, y), (junction_x, y), (junction_x, jy)], color)
        self.arrow([(junction_x, jy), dst], color)

    def loop(self, cx, top_y, color=C_OK, label=None, r=22, label_dy=-14, label_dx=0):
        """在框顶部画一个自环。"""
        x1, x2 = cx - 16, cx + 16
        d = f"M {x1} {top_y} C {x1 - 14} {top_y - r * 1.8}, {x2 + 14} {top_y - r * 1.8}, {x2} {top_y}"
        self._stroke_path(d, color, None, 1.6, arrow=True)
        if label:
            self.label(cx + label_dx, top_y - r * 1.35 + label_dy, label, color=color)

    def render(self) -> str:
        defs = []
        for color, key in self._markers.items():
            if self.style in ("handdrawn", "tech"):
                head = f'<path d="M1 1 L8 4.5 L1 8" fill="none" stroke="{color}" stroke-width="1.5"/>'
            else:
                head = f'<path d="M0 .5 L8.5 4.5 L0 8.5 z" fill="{color}"/>'
            defs.append(f'<marker id="{key}" viewBox="0 0 9 9" refX="8" refY="4.5" '
                        f'markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto">{head}</marker>')
        backdrop = f'<rect width="{self.w}" height="{self.h}" fill="{self.theme.paper}"/>'
        if self.style == "anime":
            defs.append('<pattern id="screen" width="3.5" height="3.5" patternUnits="userSpaceOnUse">'
                        '<circle cx="1.7" cy="1.7" r=".82" fill="#49304a"/></pattern>')
        elif self.style == "tech":
            defs.append('<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
                        '<path d="M40 0 H0 V40" fill="none" stroke="#1e344d" stroke-width=".6" stroke-opacity=".55"/></pattern>')
            backdrop += f'<rect width="{self.w}" height="{self.h}" fill="url(#grid)"/>'
        body = "\n".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label={quoteattr(self.title)}>\n'
            f"<title>{esc(self.title)}</title>\n<defs>{''.join(defs)}</defs>\n"
            f'{backdrop}\n{body}\n</svg>\n'
        )

    def _iter_warnings(self):
        yield from self.warnings

    def save(self, path: Path) -> Path:
        path = Path(path)
        if path.suffix.lower() != ".svg":
            raise ValueError("SVG.save() 的输出文件需要 .svg 扩展名，其他格式请用 export_diagram.py 导出。")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(), encoding="utf-8")
        for warning in self._iter_warnings():
            print(f"  警告 [{path.name}] {warning}")
        return path


class CheckedSVG(SVG):
    """为正交布局检查斜线及进入节点内侧的水平、竖直线段。"""

    def __init__(self, w: int, h: int, title: str, style="academic"):
        super().__init__(w, h, title, style=style)
        self._boxes: list[tuple[float, float, float, float]] = []
        self._segments: list[tuple[tuple[float, float], tuple[float, float]]] = []

    def rect(self, x, y, w, h, fill, stroke, rx=0, sw=1, dash=None):
        if stroke not in (C_LANE_STROKE, "none") and not (x == 0 and y == 0 and w == self.w):
            self._record_box(x, y, w, h)
        super().rect(x, y, w, h, fill, stroke, rx=rx, sw=sw, dash=dash)

    def _record_box(self, x, y, w, h):
        self._boxes.append((x, y, w, h))

    def arrow(self, pts, *args, **kwargs):
        self._segments.extend(zip(pts, pts[1:]))
        super().arrow(pts, *args, **kwargs)

    def line(self, pts, *args, **kwargs):
        self._segments.extend(zip(pts, pts[1:]))
        super().line(pts, *args, **kwargs)

    def _iter_warnings(self):
        yield from super()._iter_warnings()
        yield from crossing_warnings(self._boxes, self._segments)


# ---------- 通用小部件 ----------

def box(s, x, y, w, h, title, lines=(), stroke=C_TEXT, fill='#ffffff',
        dash=None, size=13, sub_size=11, align='middle'):
    lines = (lines,) if isinstance(lines, str) else tuple(lines)
    s.check(f"节点「{title}」", x, y, w, h)
    s.rect(x, y, w, h, fill, stroke, rx=6, dash=dash)

    anchor = {'left': 'start', 'right': 'end', 'center': 'middle'}.get(align, align)
    tx = {'start': x + 7, 'end': x + w - 7}.get(anchor, x + w / 2)
    rows = [(title, size)] + [(line, sub_size) for line in lines]
    row_gap = 2.0
    total = size + len(lines) * (sub_size + row_gap)
    if total > h - 8 + 0.5:
        s.warnings.append(f"节点「{title}」文字总高 {total:.1f}px 超过可用高度 {h - 8:g}px")
    top = y + (h - total) / 2
    for i, (label, font_size) in enumerate(rows):
        advance = text_width(label, font_size)
        if advance > w - 14 + 0.5:
            s.warnings.append(f"节点「{title}」的「{label}」文字宽 {advance:.1f}px 超过可用宽度 {w - 14:g}px")
        s.text(tx, top + font_size / 2, label, size=font_size, anchor=anchor,
               weight='bold' if i == 0 else 'normal', fill=C_TEXT if i == 0 else C_SUB)
        top += font_size + row_gap


def chip(s, cx, cy, label, w=None, h=30, stroke=C_TEXT, fill='#ffffff',
         dash=None, size=12):
    width = w if w is not None else text_width(label, size) + 24
    box(s, cx - width / 2, cy - h / 2, width, h, label,
        stroke=stroke, fill=fill, dash=dash, size=size)
    return width


def title(s: SVG, txt):
    if s.style == "anime":
        s.parts.append(f'<path d="M 25 43 l 3 -4 h {min(46, s.w/6)} l -3 4 z" fill="#a62756"/>')
        if text_width(txt, 20) + 170 < s.w:
            for index in range(7):
                y = 8 + index * 4.6
                start = s.w - 20 - (80 if index % 3 == 0 else 48)
                s.parts.append(f'<path d="M {start} {22+(y-22)*.54:.1f} L {s.w-20} {y:.1f} '
                               f'v 1.8 Z" fill="{s.color(C_TEXT)}"/>')
    if s.style == "tech":
        s.parts.append(f'<path d="M 26 42 h {s.w-52} m 0 -4 v 8" fill="none" '
                       f'stroke="{s.color(C_LANE_STROKE)}" stroke-width="1"/>')
    s.text(26, 26, txt, size=20, anchor="start", weight="bold", font=s.theme.heading)


def note(s: SVG, y, txt, x=40, size=11.5):
    s.text(x, y, txt, size=size, anchor="start", fill=C_SUB)


def hflow(s, x0, cy, items, w, gap, h=52, color=C_LINE, stroke=C_TEXT,
          fills=None):
    rectangles = []
    for i, (title, lines) in enumerate(items):
        x = x0 + i * (w + gap)
        rect = (x, cy - h / 2, w, h)
        if rectangles:
            s.arrow([(x - gap, cy), (x, cy)], color=color)
        box(s, *rect, title, lines, stroke=stroke, fill=fills[i] if fills else '#ffffff',
            size=12.5, sub_size=10.5)
        rectangles.append(rect)
    return rectangles


def vflow(s, cx, y0, items, w, h, gap, color=C_LINE, stroke=C_TEXT,
          fills=None, size=12.5, sub_size=10.5):
    rectangles = []
    for i, (title, lines) in enumerate(items):
        y = y0 + i * (h + gap)
        rect = (cx - w / 2, y, w, h)
        if rectangles:
            s.arrow([(cx, y - gap), (cx, y)], color=color)
        box(s, *rect, title, lines, stroke=stroke, fill=fills[i] if fills else '#ffffff',
            size=size, sub_size=sub_size)
        rectangles.append(rect)
    return rectangles


def lifelines(s, names, xs, top, bottom, w=124, *, dashed=()):
    from html import escape

    header_h = 44
    for index, (name, cx) in enumerate(zip(names, xs)):
        color = escape(s.color(C_LANE_STROKE), quote=True)
        s.parts.append(f'<path d="M {cx} {top + header_h} V {bottom}" fill="none" '
                       f'stroke="{color}" stroke-width="1" stroke-dasharray="5 4"/>')
        dash = '5 3' if index in dashed or name in dashed else None
        chip(s, cx, top + header_h / 2, name, w=w, h=header_h, dash=dash)


def msg(s, x1, x2, y, label, color=C_LINE, dash=None, dy=-11, *, sw=1.6):
    direction = 1 if x2 >= x1 else -1
    gap = abs(x2 - x1) / 4
    start = x1 + direction * min(4, gap)
    end = x2 - direction * min(6, gap)
    s.arrow([(start, y), (end, y)], label=label, color=color,
            dash=dash, label_dy=dy, sw=sw)


def self_note(s, x, y, text, color=C_TEXT, *, h=22, fill='#ffffff',
              padding=11, dash=None):
    size = 11
    width = text_width(text, size) + 2 * padding
    s.check(f"注释「{text}」", x - width / 2, y - h / 2, width, h)
    s.rect(x - width / 2, y - h / 2, width, h, fill, color, rx=4, dash=dash)
    s.text(x, y, text, size=size, fill=color)
