#!/usr/bin/env python3
# version: 1.2.2
# author: harry.ran
"""软件应用的技术、角色与业务视图。示例中的产品和约束均为虚构。"""

from svgkit import (
    C_BAD, C_HI, C_LANE, C_LANE_STROKE, C_LINE, C_OK, C_PILL, C_SUB, C_TEXT,
    CheckedSVG, box, note, title,
)


def topology(style="academic"):
    """无向连线表示物理邻接，虚线边框表示办公内网的范围。"""
    drawing = CheckedSVG(912, 381, "办公网络的物理拓扑", style=style)
    title(drawing, drawing.title)
    drawing.rect(26, 60, 662, 260, C_LANE, C_LANE_STROKE, rx=4, dash="6 4")
    drawing.text(44, 82, "办公内网", size=15, anchor="start", weight="bold")
    drawing.text(716, 82, "运营商网络", size=15, anchor="start", weight="bold")

    box(drawing, 49, 111, 126, 44, "工位电脑")
    box(drawing, 49, 220, 126, 44, "无线接入点")
    box(drawing, 292, 166, 134, 52, "接入交换机")
    box(drawing, 527, 166, 138, 52, "边界路由器")
    box(drawing, 748, 166, 133, 52, "运营商网关")
    drawing.store(292, 261, 134, 43, "文件服务器")

    # 从不同端口进入交换机，保留各自物理链路的身份。
    links = (
        ([(175, 133), (232, 133), (232, 177), (292, 177)], (202, 120), "以太网"),
        ([(175, 242), (232, 242), (232, 206), (292, 206)], (218, 258), "PoE 以太网"),
        ([(426, 192), (527, 192)], (477, 179), "以太网"),
        ([(359, 218), (359, 261)], (393, 239), "以太网"),
        ([(665, 192), (748, 192)], (708, 179), "WAN"),
    )
    for points, (x, y), medium in links:
        drawing.line(points)
        drawing.label(x, y, medium)
    drawing.text(26, 348, "线段表示双向连接。无线接入点通过同一根 PoE 网线传输数据并取电。",
                 size=13, anchor="start", fill=C_SUB)
    return drawing


INTERACTION_STEPS = (
    ("出示预约码", "顾客到店，出示同一预约的凭证。"),
    ("扫描预约码", "工作人员扫码，读取预约标识。"),
    ("检查预约记录", "预约系统收到核销请求，检查预约记录。"),
    ("保留原记录", "系统发现已经核销，保留已有记录。"),
    ("解释已有核销记录", "工作人员收到重复核销结果，向顾客说明。"),
    ("核对历史记录", "顾客核对已有核销记录，本次请求结束。"),
)


def interaction(style="academic", step=None):
    """职责按行，预约核销的正常和重复请求两条路径按列展开。"""
    drawing = CheckedSVG(912, 448, "到店预约的核销协作", style=style)
    title(drawing, drawing.title)
    drawing.lane(26, 60, 860, 89, "顾客")
    drawing.lane(26, 166, 860, 88, "门店工作人员")
    drawing.lane(26, 267, 860, 130, "预约系统")
    active, caption = INTERACTION_STEPS[step] if step is not None else (None, None)

    # 同列固定交接位置，两种结果各自贯穿系统、员工与顾客。
    for x, actions in (
        (166, ("出示预约码", "扫描预约码", "检查预约记录")),
        (446, ("入场", "办理入场", "写入核销记录")),
        (688, ("核对历史记录", "解释已有核销记录", "保留原记录")),
    ):
        for y, action in zip((86, 188, 294), actions):
            if action == active:
                drawing.rect(x, y, 150, 42, C_HI, C_TEXT, rx=8, sw=3.2)
                drawing.text(x+75, y+21, action, size=13, weight="bold")
            else:
                box(drawing, x, y, 150, 42, action)

    side_label = {"label_dx": 42, "label_dy": 0}
    edges = (
        ("扫描预约码", [(241, 128), (241, 188)], C_LINE, "出示凭证", side_label),
        ("检查预约记录", [(241, 230), (241, 294)], C_LINE, "核销请求", side_label),
        ("写入核销记录", [(316, 315), (446, 315)], C_OK, "有效且未核销", {}),
        ("保留原记录", [(241, 336), (241, 373), (763, 373), (763, 336)], C_BAD, "预约已核销", {"label_pos": .52}),
        ("办理入场", [(521, 294), (521, 230)], C_OK, "核销成功", side_label),
        ("入场", [(521, 188), (521, 128)], C_OK, None, {}),
        ("解释已有核销记录", [(763, 294), (763, 230)], C_BAD, "重复核销", side_label),
        ("核对历史记录", [(763, 188), (763, 128)], C_BAD, None, {}),
    )
    for destination, points, color, label, options in edges:
        drawing.arrow(points, color, label, sw=3.2 if destination == active else 1.6, **options)
    footer = (f"{step+1} / {len(INTERACTION_STEPS)}   {caption}" if caption else
              "每行对应一方职责。重复核销返回已有记录，门店据此向顾客说明。")
    drawing.text(26, 418, footer, size=13, anchor="start", fill=C_TEXT if caption else C_SUB)
    return drawing


def journey(style='academic'):
    """返回可渲染及导出的虚构用户旅程示例。"""
    heading = '读者旅程 · 预约图书与到馆取书'
    s = CheckedSVG(836, 292, heading, style=style)
    title(s, heading)
    note(s, 57, '读者希望在出发前确认图书可取，并在保留期限内借到所需版本。', x=26, size=13)

    stages = [
        ('找书', '馆藏检索页', '搜索书名，核对版本', '多个版本难以区分', '按作者或 ISBN 筛选'),
        ('预约', '分馆库存与预约页', '选择取书馆，提交预约', '首选馆无可约副本', '改选有库存的分馆'),
        ('等候', '到馆通知、预约记录', '确认可取日期与取书期限', '未收到到馆通知', '打开预约记录查看状态'),
        ('取书', '分馆取书服务台', '出示借阅证，办理借出', '取书架上找不到预约书', '凭预约号请馆员协助查找'),
    ]
    row_names = ('触点', '读者行动', '可能遇到的阻力', '恢复方式')
    row_y = (141, 181, 221, 261)
    s.text(26, 97, '阶段', size=13, anchor='start', weight='bold')
    for label, y in zip(row_names, row_y):
        s.text(26, y, label, size=13, anchor='start', weight='bold')
    for y in (121, 161, 201, 241, 281):
        s.line([(26, y), (810, y)], color=C_LANE_STROKE, sw=0.8)

    for index, (stage, *details) in enumerate(stages):
        x = 137 + index * 170
        if index:
            s.arrow([(x - 31, 97), (x - 4, 97)], sw=1.2)
        box(s, x, 80, 135, 34, stage, size=14,
            fill=C_HI if index == len(stages) - 1 else C_PILL)
        for detail, y in zip(details, row_y):
            s.text(x, y, detail, size=12.5, anchor='start', fill=C_SUB)
    return s


def context(style="academic"):
    """从同一次门店预约看产品边界、两类用户及外部服务。"""
    drawing = CheckedSVG(880, 350, "一次门店预约涉及哪些参与方", style=style)
    title(drawing, drawing.title)
    drawing.rect(310, 75, 246, 208, C_LANE, C_LANE_STROKE, dash="6 4")
    drawing.text(330, 96, "本产品负责", size=14, weight="bold", anchor="start")
    box(drawing, 342, 142, 182, 70, "预约服务", ["预约记录、入场凭证和核销结果"])
    box(drawing, 28, 81, 130, 54, "顾客")
    box(drawing, 28, 218, 130, 54, "门店工作人员")
    box(drawing, 676, 149, 166, 56, "外部消息服务")
    drawing.arrow([(158, 108), (240, 108), (240, 160), (342, 160)],
                  label="预约或取消", label_pos=.19)
    drawing.arrow([(158, 245), (240, 245), (240, 194), (342, 194)],
                  label="查询与核销", label_pos=.19, label_dy=15)
    drawing.arrow([(524, 177), (676, 177)], label="请求发送通知")
    note(drawing, 316, "线上的动作表示产品与外部参与方的关系。虚线圈出本产品维护的能力。", x=28, size=13)
    return drawing


def entity(style="academic"):
    """一个预约模型的三条关联，以两端基数表达约束。"""
    drawing = CheckedSVG(872, 374, "预约模型中的关系与数量约束", style=style)
    title(drawing, drawing.title)
    box(drawing, 28, 94, 147, 92, "顾客", ["客户编号"])
    box(drawing, 350, 94, 164, 92, "预约", ["预约编号", "预约状态"])
    box(drawing, 681, 94, 164, 92, "核销记录", ["核销编号", "核销时间"])
    box(drawing, 350, 252, 164, 62, "可预约时段", ["时段编号"])
    for start, end, label in [(175, 350, "提交"), (514, 681, "对应")]:
        drawing.line([(start, 140), (end, 140)])
        drawing.text((start + end) / 2, 124, label)
    for x, value in [(191, "1"), (329, "0..*"), (530, "1"), (660, "0..1")]:
        drawing.text(x, 158, value, size=12, fill=C_SUB)
    drawing.line([(432, 186), (432, 252)])
    drawing.text(413, 200, "0..*", size=12, fill=C_SUB)
    drawing.text(413, 238, "1", size=12, fill=C_SUB)
    drawing.text(455, 218, "选定", anchor="start")
    note(drawing, 347, "读法举例：一条预约只属于一名顾客，可以有零条或一条核销记录。", x=28, size=13)
    return drawing
