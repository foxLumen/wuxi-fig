#!/usr/bin/env python3
# version: 1.3.1
# author: harry.ran
"""软件应用的技术、角色与业务视图。示例中的产品和约束均为虚构。"""

from svgkit import (
    C_BAD, C_HI, C_LANE, C_LANE_STROKE, C_LINE, C_OK, C_PILL, C_SUB, C_TEXT,
    CheckedSVG, box, note, title,
)


def labels(lang):
    """Select text before measuring it, so both languages use the same layout checks."""
    if lang not in ("en", "zh-CN"):
        raise ValueError(f"Unsupported language: {lang}")
    return lambda zh, en: en if lang == "en" else zh


def topology(style="academic", *, lang="zh-CN"):
    """无向连线表示物理邻接，虚线边框表示办公内网的范围。"""
    t = labels(lang)
    drawing = CheckedSVG(912, 381, t("办公网络的物理拓扑", "Office network"), style=style)
    title(drawing, drawing.title)
    drawing.rect(26, 60, 662, 260, C_LANE, C_LANE_STROKE, rx=4, dash="6 4")
    drawing.text(44, 82, t("办公内网", "Office LAN"), size=15, anchor="start", weight="bold")
    drawing.text(716, 82, t("运营商网络", "ISP network"), size=15, anchor="start", weight="bold")

    box(drawing, 49, 111, 126, 44, t("工位电脑", "Desktop"))
    box(drawing, 49, 220, 126, 44, t("无线接入点", "Access point"))
    box(drawing, 292, 166, 134, 52, t("接入交换机", "Access switch"))
    box(drawing, 527, 166, 138, 52, t("边界路由器", "Edge router"))
    box(drawing, 748, 166, 133, 52, t("运营商网关", "ISP gateway"))
    drawing.store(292, 261, 134, 43, t("文件服务器", "File server"))

    # 从不同端口进入交换机，保留各自物理链路的身份。
    links = (
        ([(175, 133), (232, 133), (232, 177), (292, 177)], (211, 120), t("以太网", "Ethernet")),
        ([(175, 242), (232, 242), (232, 206), (292, 206)], (218, 258), t("PoE 以太网", "PoE")),
        ([(426, 192), (527, 192)], (477, 179), t("以太网", "Ethernet")),
        ([(359, 218), (359, 261)], (393, 239), t("以太网", "Ethernet")),
        ([(665, 192), (748, 192)], (708, 179), "WAN"),
    )
    for points, (x, y), medium in links:
        drawing.line(points)
        drawing.label(x, y, medium)
    drawing.text(26, 348, t("线段表示双向连接。无线接入点通过同一根 PoE 网线传输数据并取电。", "One Ethernet cable carries both power and data to the access point."),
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


INTERACTION_STEPS_EN = (
    ("Show code", "The customer presents a booking code."),
    ("Scan code", "A staff member scans the code."),
    ("Check booking", "The service looks up the booking."),
    ("Keep first entry", "The code has already been used. The original check-in stays on file."),
    ("Explain prior visit", "The staff member explains the earlier check-in."),
    ("Review past visit", "The customer checks the time of the first scan."),
)


def interaction(style="academic", step=None, *, lang="zh-CN"):
    """职责按行，预约核销的正常和重复请求两条路径按列展开。"""
    t = labels(lang)
    drawing = CheckedSVG(912, 448, t("到店预约的核销协作", "Booking check-in"), style=style)
    title(drawing, drawing.title)
    drawing.lane(26, 60, 860, 89, t("顾客", "Customer"))
    drawing.lane(26, 166, 860, 88, t("门店工作人员", "Staff"))
    drawing.lane(26, 267, 860, 130, t("预约系统", "Booking service"))
    steps = t(INTERACTION_STEPS, INTERACTION_STEPS_EN)
    active, caption = steps[step] if step is not None else (None, None)

    # 同列固定交接位置，两种结果各自贯穿系统、员工与顾客。
    for x, actions in (
        (166, (t("出示预约码", "Show code"), t("扫描预约码", "Scan code"), t("检查预约记录", "Check booking"))),
        (446, (t("入场", "Enter"), t("办理入场", "Admit customer"), t("写入核销记录", "Record check-in"))),
        (688, (t("核对历史记录", "Review past visit"), t("解释已有核销记录", "Explain prior visit"), t("保留原记录", "Keep first entry"))),
    ):
        for y, action in zip((86, 188, 294), actions):
            if action == active:
                drawing.rect(x, y, 150, 42, C_HI, C_TEXT, rx=8, sw=3.2)
                drawing.text(x+75, y+21, action, size=13, weight="bold")
            else:
                box(drawing, x, y, 150, 42, action)

    side_label = {"label_dx": 42, "label_dy": 0}
    edges = (
        (t("扫描预约码", "Scan code"), [(241, 128), (241, 188)], C_LINE, t("出示凭证", "Code"), side_label),
        (t("检查预约记录", "Check booking"), [(241, 230), (241, 294)], C_LINE, t("核销请求", "Check in"), side_label),
        (t("写入核销记录", "Record check-in"), [(316, 315), (446, 315)], C_OK, t("有效且未核销", "Valid, unused"), {}),
        (t("保留原记录", "Keep first entry"), [(241, 336), (241, 373), (763, 373), (763, 336)], C_BAD, t("预约已核销", "Already checked in"), {"label_pos": .52}),
        (t("办理入场", "Admit customer"), [(521, 294), (521, 230)], C_OK, t("核销成功", "Success"), side_label),
        (t("入场", "Enter"), [(521, 188), (521, 128)], C_OK, None, {}),
        (t("解释已有核销记录", "Explain prior visit"), [(763, 294), (763, 230)], C_BAD, t("重复核销", "Duplicate"), side_label),
        (t("核对历史记录", "Review past visit"), [(763, 188), (763, 128)], C_BAD, None, {}),
    )
    for destination, points, color, label, options in edges:
        drawing.arrow(points, color, label, sw=3.2 if destination == active else 1.6, **options)
    footer = (f"{step+1} / {len(steps)}   {caption}" if caption else
              t("重复扫码时，系统返回首次核销记录。", "A second scan retrieves the original check-in without adding a new entry."))
    drawing.text(26, 418, footer, size=13, anchor="start", fill=C_TEXT if caption else C_SUB)
    return drawing


def journey(style="academic", *, lang="zh-CN"):
    """返回可渲染及导出的虚构用户旅程示例。"""
    t = labels(lang)
    heading = t("读者旅程 · 预约图书与到馆取书", "Library pickup")
    s = CheckedSVG(836, 292, heading, style=style)
    title(s, heading)
    note(s, 57, t("读者希望在出发前确认图书可取，并在保留期限内借到所需版本。",
                  "The reader needs the right edition and a confirmed pickup date."), x=26, size=13)
    stages = [
        t(("找书", "馆藏检索页", "搜索书名，核对版本", "多个版本难以区分", "按作者或 ISBN 筛选"),
          ("Search", "Catalog", "Check the edition", "Similar editions", "Filter by ISBN")),
        t(("预约", "分馆库存与预约页", "选择取书馆，提交预约", "首选馆无可约副本", "改选有库存的分馆"),
          ("Hold", "Branch inventory", "Choose a branch", "No copies available", "Try another branch")),
        t(("等候", "到馆通知、预约记录", "确认可取日期与取书期限", "未收到到馆通知", "打开预约记录查看状态"),
          ("Wait", "Email or account", "Check pickup dates", "Missing email", "Check account status")),
        t(("取书", "分馆取书服务台", "出示借阅证，办理借出", "取书架上找不到预约书", "凭预约号请馆员协助查找"),
          ("Pick up", "Pickup desk", "Show library card", "Book missing on shelf", "Show hold ID to staff")),
    ]
    row_names = t(("触点", "读者行动", "可能遇到的阻力", "恢复方式"), ("Channel", "Action", "Problem", "Next step"))
    row_y = (141, 181, 221, 261)
    s.text(26, 97, t("阶段", "Stage"), size=13, anchor="start", weight="bold")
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


def context(style="academic", *, lang="zh-CN"):
    """从同一次门店预约看产品边界、两类用户及外部服务。"""
    t = labels(lang)
    drawing = CheckedSVG(880, 350, t("门店预约的系统边界", "Booking service boundary"), style=style)
    title(drawing, drawing.title)
    drawing.rect(310, 75, 246, 208, C_LANE, C_LANE_STROKE, dash="6 4")
    drawing.text(330, 96, t("本产品负责", "In scope"), size=14, weight="bold", anchor="start")
    box(drawing, 342, 142, 182, 70, t("预约服务", "Booking service"), [t("预约记录、入场凭证和核销结果", "Bookings, passes, check-ins")])
    box(drawing, 28, 81, 130, 54, t("顾客", "Customer"))
    box(drawing, 28, 218, 130, 54, t("门店工作人员", "Staff"))
    box(drawing, 676, 149, 166, 56, t("外部消息服务", "Messaging service"))
    drawing.arrow([(158, 108), (240, 108), (240, 160), (342, 160)],
                  label=t("预约或取消", "Book or cancel"), label_pos=.22)
    drawing.arrow([(158, 245), (240, 245), (240, 194), (342, 194)],
                  label=t("查询与核销", "Find or check in"), label_pos=.22, label_dy=15)
    drawing.arrow([(524, 177), (676, 177)], label=t("请求发送通知", "Send notification"))
    note(drawing, 316, t("预约服务保管入场凭证，外部消息服务负责发送通知。", "The booking service owns the pass. A separate provider sends the notification."), x=28, size=13)
    return drawing


def entity(style="academic", *, lang="zh-CN"):
    """一个预约模型的三条关联，以两端基数表达约束。"""
    t = labels(lang)
    drawing = CheckedSVG(872, 374, t("预约模型中的关系与数量约束", "Booking data model"), style=style)
    title(drawing, drawing.title)
    box(drawing, 28, 94, 147, 92, t("顾客", "Customer"), [t("客户编号", "Customer ID")])
    box(drawing, 350, 94, 164, 92, t("预约", "Booking"), [t("预约编号", "Booking ID"), t("预约状态", "Status")])
    box(drawing, 681, 94, 164, 92, t("核销记录", "Check-in"), [t("核销编号", "Check-in ID"), t("核销时间", "Time")])
    box(drawing, 350, 252, 164, 62, t("可预约时段", "Time slot"), [t("时段编号", "Slot ID")])
    for start, end, label in [(175, 350, t("提交", "makes")), (514, 681, t("对应", "has"))]:
        drawing.line([(start, 140), (end, 140)])
        drawing.text((start + end) / 2, 124, label)
    for x, value in [(191, "1"), (329, "0..*"), (530, "1"), (660, "0..1")]:
        drawing.text(x, 158, value, size=12, fill=C_SUB)
    drawing.line([(432, 186), (432, 252)])
    drawing.text(413, 200, "0..*", size=12, fill=C_SUB)
    drawing.text(413, 238, "1", size=12, fill=C_SUB)
    drawing.text(455, 218, t("选定", "reserves"), anchor="start")
    note(drawing, 347, t("一条预约只属于一名顾客，最多对应一条核销记录。", "Each booking belongs to one customer and has at most one check-in."), x=28, size=13)
    return drawing
