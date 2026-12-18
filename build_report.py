#!/usr/bin/env python3
"""Short IDEF0 lab: meeting-room booking. Diagrams + report."""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path("/Users/quad/Documents/labi/iimpi")
DIAG = ROOT / "diagrams"
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONTB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def text_size(fnt, text):
    b = fnt.getbbox(text)
    return b[2] - b[0], b[3] - b[1]


def label(draw, xy, text, fnt, anchor="lt"):
    lines = text.split("\n")
    sizes = [text_size(fnt, line) for line in lines]
    w = max(s[0] for s in sizes)
    gap = 3
    h = sum(s[1] for s in sizes) + gap * (len(lines) - 1)
    x, y = xy
    if "m" in anchor:
        x -= w / 2
    if "r" in anchor:
        x -= w
    if "b" in anchor:
        y -= h
    if anchor.endswith("c"):
        y -= h / 2
    pad = 3
    draw.rectangle([x - pad, y - pad, x + w + pad, y + h + pad], fill="white")
    cy = y
    for line, (lw, lh) in zip(lines, sizes):
        lx = x
        if "m" in anchor:
            lx = x + (w - lw) / 2
        draw.text((lx, cy), line, font=fnt, fill="black")
        cy += lh + gap
    return x, y, w, h


def arrow_head(draw, start, end, size=14):
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    p1 = (
        end[0] - size * math.cos(ang) + size * 0.45 * math.sin(ang),
        end[1] - size * math.sin(ang) - size * 0.45 * math.cos(ang),
    )
    p2 = (
        end[0] - size * math.cos(ang) - size * 0.45 * math.sin(ang),
        end[1] - size * math.sin(ang) + size * 0.45 * math.cos(ang),
    )
    draw.polygon([end, p1, p2], fill="black")


def poly(draw, pts, width=3):
    draw.line(pts, fill="black", width=width, joint="curve")
    arrow_head(draw, pts[-2], pts[-1], size=14)


def hline_hop(draw, y, x0, x1, hop_x, hop_r=14):
    """Horizontal arrow that jumps over a vertical line instead of joining it."""
    draw.line([(x0, y), (hop_x - hop_r, y)], fill="black", width=3)
    draw.arc(
        [hop_x - hop_r, y - hop_r * 2, hop_x + hop_r, y],
        0,
        180,
        fill="black",
        width=3,
    )
    draw.line([(hop_x + hop_r, y), (x1, y)], fill="black", width=3)
    arrow_head(draw, (x1 - 20, y), (x1, y), size=14)


def block_h(text, fnt):
    lines = text.split("\n")
    sizes = [text_size(fnt, line) for line in lines]
    return sum(s[1] for s in sizes) + 3 * (len(lines) - 1)


def save_cropped(img, path, pad=28):
    mask = img.convert("L").point(lambda p: 0 if p > 248 else 255)
    bbox = mask.getbbox()
    if not bbox:
        img.save(path)
        return
    l, t, r, b = bbox
    img.crop(
        (
            max(0, l - pad),
            max(0, t - pad),
            min(img.width, r + pad),
            min(img.height, b + pad),
        )
    ).save(path)


def box(draw, x, y, w, h, title, code, title_font, code_font):
    draw.rectangle([x, y, x + w, y + h], outline="black", width=3, fill="white")
    lines = title.split("\n")
    sizes = [text_size(title_font, line) for line in lines]
    total_h = sum(s[1] for s in sizes) + 4 * (len(lines) - 1)
    cy = y + (h - total_h) / 2 - 6
    for line, (lw, lh) in zip(lines, sizes):
        draw.text((x + (w - lw) / 2, cy), line, font=title_font, fill="black")
        cy += lh + 4
    cw, ch = text_size(code_font, code)
    draw.text((x + w - cw - 10, y + h - ch - 8), code, font=code_font, fill="black")


def new_canvas(w, h):
    img = Image.new("RGB", (w, h), "white")
    return img, ImageDraw.Draw(img)


def draw_a0_context():
    W, H = 1600, 980
    img, d = new_canvas(W, H)
    tf, cf, lf = font(36, True), font(26, True), font(32)
    title_f = font(34, True)
    label(d, (W / 2, 18), "A-0. Контекст: вся система одним блоком", title_f, "mt")

    x, y, w, h = 500, 250, 620, 250
    box(d, x, y, w, h, "Обеспечить бронирование\nпереговорной комнаты", "A-0", tf, cf)

    poly(d, [(40, 330), (x, 330)])
    label(d, (48, 330 - block_h("Заявка\nсотрудника", lf) - 16), "Заявка\nсотрудника", lf, "lt")
    poly(d, [(40, 460), (x, 460)])
    label(d, (48, 460 - block_h("Сведения\nо комнатах", lf) - 16), "Сведения\nо комнатах", lf, "lt")

    cx = x + w / 2
    poly(d, [(cx, 130), (cx, y)])
    label(d, (cx, 122), "Правила бронирования", lf, "mb")

    poly(d, [(x + w, 375), (W - 30, 375)])
    label(d, (W - 40, 300), "Ответ\nсотруднику", lf, "rt")

    poly(d, [(x + 150, y + h + 150), (x + 150, y + h)])
    label(d, (x + 164, y + h + 150), "Веб-интерфейс", lf, "lb")
    poly(d, [(x + w - 150, y + h + 150), (x + w - 150, y + h)])
    label(d, (x + w - 136, y + h + 150), "База данных", lf, "lb")

    path = DIAG / "A-0.png"
    save_cropped(img, path)
    return path


def draw_a0():
    W, H = 1780, 1100
    img, d = new_canvas(W, H)
    tf, cf, lf = font(32, True), font(24, True), font(28)
    title_f = font(32, True)
    label(d, (W / 2, 12), "A0. Из чего состоит бронирование", title_f, "mt")

    # x, y, w, h
    b1 = (360, 160, 300, 120)
    b2 = (740, 450, 300, 120)
    b3 = (1120, 750, 300, 120)
    box(d, *b1, "Принять заявку", "A1", tf, cf)
    box(d, *b2, "Забронировать\nкомнату", "A2", tf, cf)
    box(d, *b3, "Сообщить\nрезультат", "A3", tf, cf)

    bus_y = 100
    c1, c2, c3 = b1[0] + b1[2] / 2, b2[0] + b2[2] / 2, b3[0] + b3[2] / 2
    d.line([(c1, bus_y), (c3, bus_y)], fill="black", width=3)
    label(d, ((c1 + c3) / 2, bus_y - 6), "Правила бронирования", lf, "mb")
    for cx, top in ((c1, b1[1]), (c2, b2[1]), (c3, b3[1])):
        poly(d, [(cx, bus_y), (cx, top)])
        d.ellipse((cx - 5, bus_y - 5, cx + 5, bus_y + 5), fill="black")

    in1 = b1[1] + 42
    out1 = b1[1] + 88
    poly(d, [(30, in1), (b1[0], in1)])
    t = "Заявка\nсотрудника"
    label(d, (36, in1 - block_h(t, lf) - 12), t, lf, "lt")

    in2 = b2[1] + 36
    out_in = b2[1] + 90
    gutter = b2[0] - 46
    hline_hop(d, in2, 30, b2[0], gutter)
    t = "Сведения\nо комнатах"
    label(d, (36, in2 - block_h(t, lf) - 12), t, lf, "lt")

    poly(d, [(b1[0] + b1[2], out1), (gutter, out1), (gutter, out_in), (b2[0], out_in)])
    label(d, (gutter + 12, b2[1] - 78), "Принятая\nзаявка", lf, "lt")

    out2 = b2[1] + 60
    in3 = b3[1] + 78
    gutter2 = b3[0] - 46
    poly(d, [(b2[0] + b2[2], out2), (gutter2, out2), (gutter2, in3), (b3[0], in3)])
    label(d, (b2[0] + 20, b2[1] + b2[3] + 78), "Результат\nбронирования", lf, "lt")

    poly(d, [(b3[0] + b3[2], in3), (W - 24, in3)])
    label(d, (b3[0] + b3[2] + 14, in3 - 74), "Ответ\nсотруднику", lf, "lt")

    def mech(b, text):
        mx = b[0] + 48
        poly(d, [(mx, b[1] + b[3] + 58), (mx, b[1] + b[3])])
        label(d, (mx - 12, b[1] + b[3] + 58), text, lf, "rb")

    mech(b1, "Веб-интерфейс")
    mech(b2, "База данных")
    mech(b3, "Веб-интерфейс")

    path = DIAG / "A0.png"
    save_cropped(img, path)
    return path


def draw_a2():
    W, H = 1900, 1120
    img, d = new_canvas(W, H)
    tf, cf, lf = font(30, True), font(24, True), font(28)
    title_f = font(32, True)
    label(d, (W / 2, 12), "A2. Как бронируется комната", title_f, "mt")

    b1 = (360, 160, 320, 130)
    b2 = (740, 450, 320, 130)
    b3 = (1120, 750, 320, 130)
    box(d, *b1, "Проверить заявку", "A21", tf, cf)
    box(d, *b2, "Найти свободную\nкомнату", "A22", tf, cf)
    box(d, *b3, "Зафиксировать\nрезультат", "A23", tf, cf)

    bus_y = 100
    c1, c2, c3 = b1[0] + b1[2] / 2, b2[0] + b2[2] / 2, b3[0] + b3[2] / 2
    d.line([(c1, bus_y), (c3, bus_y)], fill="black", width=3)
    label(d, ((c1 + c3) / 2, bus_y - 6), "Правила бронирования", lf, "mb")
    for cx, top in ((c1, b1[1]), (c2, b2[1]), (c3, b3[1])):
        poly(d, [(cx, bus_y), (cx, top)])
        d.ellipse((cx - 5, bus_y - 5, cx + 5, bus_y + 5), fill="black")

    y1 = b1[1] + 50
    poly(d, [(30, y1), (b1[0], y1)])
    label(d, (36, y1 - 82), "Принятая\nзаявка", lf, "lt")

    y2 = b2[1] + 50
    poly(d, [(30, y2), (b2[0], y2)])
    label(d, (36, y2 - 82), "Сведения\nо комнатах", lf, "lt")

    gutter = b2[0] - 40
    poly(d, [(b1[0] + b1[2], y1), (gutter, y1), (gutter, y2), (b2[0], y2)])
    label(d, (gutter - 210, b1[1] + b1[3] + 16), "Проверенная\nзаявка", lf, "lt")

    y3 = b3[1] + 50
    gutter2 = b3[0] - 40
    poly(d, [(b2[0] + b2[2], y2), (gutter2, y2), (gutter2, y3), (b3[0], y3)])
    label(d, (gutter2 - 200, b2[1] + b2[3] + 16), "Выбранная\nкомната", lf, "lt")

    poly(d, [(b3[0] + b3[2], y3), (W - 24, y3)])
    label(d, (b3[0] + b3[2] + 12, y3 - 82), "Результат\nбронирования", lf, "lt")

    def mech(b):
        mx = b[0] + 78
        poly(d, [(mx, b[1] + b[3] + 64), (mx, b[1] + b[3])])
        label(d, (mx - 8, b[1] + b[3] + 64), "База данных", lf, "rb")

    mech(b1)
    mech(b2)
    mech(b3)

    path = DIAG / "A2.png"
    img.save(path)
    return path


def set_run_font(run, name="Times New Roman", size=14, bold=False, italic=False):
    run.font.name = name
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def add_p(doc, text, *, bold=False, center=False, size=14, space_before=0, space_after=6, first_line=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if first_line and not center:
        pf.first_line_indent = Cm(1.25)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p


def add_h(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run(text)
    set_run_font(run, size=14, bold=True)
    return p


def shade_cell(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "000000")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def add_table(doc, headers, rows, col_widths):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        run = p.add_run(h)
        set_run_font(run, size=11, bold=True)
        shade_cell(cell, "E8E8E8")
        set_cell_border(cell)
        cell.width = Cm(col_widths[i])
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            run = p.add_run(text)
            set_run_font(run, size=11)
            set_cell_border(cell)
            cell.width = Cm(col_widths[c])
    # tbl grid widths
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    total = int(sum(col_widths) * 567)
    tblW.set(qn("w:w"), str(total))
    tblW.set(qn("w:type"), "dxa")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_picture(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(16.2))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.first_line_indent = Cm(0)
    r = cap.add_run(caption)
    set_run_font(r, size=12, italic=True)


def build_doc(a0, decomp, a2):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    add_p(doc, "ОТЧЁТ", bold=True, center=True, size=16, space_after=2, first_line=False)
    add_p(
        doc,
        "Функциональная модель системы бронирования\nпереговорных комнат методом SADT (IDEF0)",
        bold=True,
        center=True,
        size=16,
        space_after=10,
        first_line=False,
    )

    add_h(doc, "1. Цель и точка зрения")
    add_p(
        doc,
        "Цель работы — освоить метод SADT и построить функциональную модель системы бронирования переговорных комнат в нотации IDEF0: что система делает, какие данные получает и отдаёт, какими правилами управляется и чем выполняется работа.",
    )
    add_p(
        doc,
        "Точка зрения — системный аналитик, который описывает функции до проектирования программы. Сотрудник находится снаружи: он подаёт заявку и получает ответ. Администратор тоже снаружи: он задаёт правила, но сам бронирование не выполняет.",
    )

    add_h(doc, "2. Что моделируем")
    add_p(
        doc,
        "В организации несколько переговорных комнат. Сотрудник на сайте указывает дату, время и число участников. Система проверяет заявку, находит свободную подходящую комнату, записывает бронь и показывает ответ: подтверждение или отказ с причиной.",
    )
    add_p(
        doc,
        "Внутри модели три действия: принять заявку, забронировать комнату, сообщить результат. За пределами модели остаются учётные записи сотрудников, почта и то, как люди фактически пользуются комнатой. Отмена и перенос брони в эту работу не входят.",
    )
    add_p(
        doc,
        "Стрелки читаются по правилу ICOM: вход слева, управление сверху, выход справа, механизм снизу. Блоки названы глаголами и стоят по диагонали сверху вниз — в том порядке, в каком выполняется работа. На диаграмме от 3 до 6 блоков.",
    )

    add_h(doc, "3. Контекстная диаграмма A-0")
    add_p(
        doc,
        "На контексте система — один блок. Так видно границу: что приходит снаружи, что уходит наружу, какие правила действуют и какие средства нужны.",
    )
    add_picture(doc, a0, "Рисунок 1 — Контекстная диаграмма A-0")
    add_table(
        doc,
        ["Стрелка", "Тип", "Смысл"],
        [
            ["Заявка сотрудника", "Вход", "Кто, на какую дату и время, сколько участников"],
            ["Сведения о комнатах", "Вход", "Номер, вместимость, оборудование, занятость"],
            ["Правила бронирования", "Управление", "Длительность брони, на сколько дней вперёд можно занять комнату, кому это разрешено"],
            ["Ответ сотруднику", "Выход", "Подтверждение (комната, время, номер брони) или отказ с причиной"],
            ["Веб-интерфейс", "Механизм", "Страница, где подают заявку и читают ответ"],
            ["База данных", "Механизм", "Хранит комнаты и брони"],
        ],
        [5.2, 3.0, 9.3],
    )
    add_p(
        doc,
        "Правила — это не данные заявки. Они не превращаются в ответ, а только ограничивают, как выполнять работу. Сайт и база тоже не функции: это средства, которыми функции выполняются. Поэтому они стоят снизу, а не слева.",
    )

    add_h(doc, "4. Диаграмма A0")
    add_p(
        doc,
        "Блок A-0 раскрыт на три шага. Это вся система, и дальше каждого шага уже достаточно для объяснения.",
    )
    add_picture(doc, decomp, "Рисунок 2 — Декомпозиция A0")
    add_table(
        doc,
        ["Блок", "Вход", "Управление", "Выход", "Механизм"],
        [
            ["A1 Принять заявку", "Заявка сотрудника", "Правила бронирования", "Принятая заявка", "Веб-интерфейс"],
            ["A2 Забронировать комнату", "Принятая заявка; сведения о комнатах", "Правила бронирования", "Результат бронирования", "База данных"],
            ["A3 Сообщить результат", "Результат бронирования", "Правила бронирования", "Ответ сотруднику", "Веб-интерфейс"],
        ],
        [4.0, 3.6, 3.2, 3.4, 3.3],
    )
    add_p(
        doc,
        "A1 забирает заявку с сайта. A2 по правилам и данным о комнатах либо создаёт бронь, либо готовит отказ. A3 показывает сотруднику тот же результат на сайте. Между блоками всего две стрелки: «Принятая заявка» и «Результат бронирования».",
    )

    add_h(doc, "5. Диаграмма A2")
    add_p(
        doc,
        "Подробно раскрыт только блок A2 — в нём вся логика. A1 и A3 не раскладываются: каждый из них одно действие, принимать форму и показать ответ.",
    )
    add_picture(doc, a2, "Рисунок 3 — Декомпозиция блока A2")
    add_table(
        doc,
        ["Блок", "Вход", "Выход", "Механизм"],
        [
            ["A21 Проверить заявку", "Принятая заявка", "Проверенная заявка", "База данных"],
            ["A22 Найти свободную комнату", "Проверенная заявка; сведения о комнатах", "Выбранная комната", "База данных"],
            ["A23 Зафиксировать результат", "Выбранная комната", "Результат бронирования", "База данных"],
        ],
        [5.5, 5.2, 3.8, 3.0],
    )
    add_p(
        doc,
        "У всех трёх блоков одно управление — правила бронирования, и один механизм — база данных. На рисунке это общая верхняя стрелка и нижние стрелки «База данных», чтобы не повторять одну и ту же подпись у каждого блока.",
    )
    add_p(
        doc,
        "A21 проверяет, что заявка заполнена и сотрудник имеет право бронировать. A22 выбирает свободную комнату по времени и вместимости. A23 записывает итог. Если заявка неверная или комнаты нет, отказ формируется в A21 или A22 и выходит из блока A2 по стрелке «Результат бронирования»: следующие шаги цепочки для этой заявки не выполняются. На диаграмме показан основной путь, чтобы у блока остался один понятный выход.",
    )

    add_h(doc, "6. Словарь стрелок")
    add_table(
        doc,
        ["Стрелка", "Где", "От → к"],
        [
            ["Заявка сотрудника", "Вход системы", "Сотрудник → A1"],
            ["Сведения о комнатах", "Вход системы", "Справочник комнат → A2 (внутри A2 — в A22)"],
            ["Правила бронирования", "Управление", "→ A1, A2, A3; внутри A2 — на A21, A22, A23"],
            ["Ответ сотруднику", "Выход системы", "A3 → сотрудник"],
            ["Веб-интерфейс", "Механизм", "A1 и A3"],
            ["База данных", "Механизм", "A2; внутри A2 — A21, A22, A23"],
            ["Принятая заявка", "Между блоками A0", "A1 → A2, на диаграмме A2 входит в A21"],
            ["Результат бронирования", "Между блоками A0", "A2 → A3; на диаграмме A2 выходит из A23"],
            ["Проверенная заявка", "Внутри A2", "A21 → A22"],
            ["Выбранная комната", "Внутри A2", "A22 → A23"],
        ],
        [5.0, 4.2, 8.3],
    )
    add_p(
        doc,
        "Бронь — запись в базе: комната закреплена за сотрудником на интервал времени. Заявка — просьба такую запись создать. Декомпозиция — раскрытие блока на подблоки так, чтобы все внешние стрелки родителя сохранились.",
    )

    add_h(doc, "7. Проверка согласованности")
    add_p(
        doc,
        "У потомка те же внешние стрелки, что у родителя. Новых входов, выходов, управлений и механизмов на нижних диаграммах нет.",
    )
    add_table(
        doc,
        ["Родитель", "Стрелка", "Куда попадает у потомка"],
        [
            ["A-0", "Заявка сотрудника", "Вход A1"],
            ["A-0", "Сведения о комнатах", "Вход A2"],
            ["A-0", "Правила бронирования", "Управление A1, A2, A3"],
            ["A-0", "Ответ сотруднику", "Выход A3"],
            ["A-0", "Веб-интерфейс", "Механизм A1 и A3"],
            ["A-0", "База данных", "Механизм A2"],
            ["A2", "Принятая заявка", "Вход A21"],
            ["A2", "Сведения о комнатах", "Вход A22"],
            ["A2", "Правила бронирования", "Управление A21, A22, A23"],
            ["A2", "Результат бронирования", "Выход A23"],
            ["A2", "База данных", "Механизм A21, A22, A23"],
        ],
        [3.0, 5.5, 9.0],
    )
    add_p(
        doc,
        "На каждой диаграмме три блока, висячих стрелок нет, у каждого блока есть управление и выход. Блоки названы глаголами, стрелки — существительными.",
    )

    add_h(doc, "8. Вывод")
    add_p(
        doc,
        "Построена модель из трёх диаграмм: контекст A-0, разложение системы на A1–A3 и разложение бронирования на A21–A23. Входы отделены от правил и от механизмов: заявка и комнаты — это данные, правила только управляют, сайт и база только выполняют работу. По блокам A0 уже видно три части будущей программы: приём заявки, бронирование и ответ сотруднику.",
    )

    out = ROOT / "Отчет_IDEF0_бронирование.docx"
    doc.save(out)
    return out


def build_speech():
    text = """Как рассказать эту лабораторную

Одно предложение
Система бронирует переговорную комнату: принимает заявку, записывает бронь и показывает сотруднику ответ.

Дальше по диаграммам

1. A-0 — это вся система одним квадратом.
   Слева данные: заявка и сведения о комнатах.
   Сверху правила: они не перерабатываются, они только ограничивают работу.
   Справа ответ сотруднику: либо «комната забронирована», либо отказ.
   Снизу средства: сайт и база. Это не функции, а то, чем функции выполняются.

2. A0 — тот же квадрат, разрезанный на три шага по порядку:
   A1 принять заявку с сайта,
   A2 забронировать комнату в базе,
   A3 показать ответ на сайте.
   Связи между ними две: принятая заявка и результат бронирования.

3. A2 раскрыт ещё на три шага, потому что логика именно здесь:
   A21 проверить заявку,
   A22 найти свободную комнату,
   A23 записать результат.
   A1 и A3 не раскрывал: там нечего делить, это одно действие.

Если спросят «а где отказ?»
Отказ — это не отдельная система и не четвёртая функция. Это тот же выход «результат бронирования», только с причиной: нет права, неверные данные или нет свободной комнаты. Он возникает в A21 или A22, и на этом обработка заявки заканчивается.

Если спросят «почему стрелки сверху и снизу разные?»
Сверху — управление (правила). Снизу — механизм (сайт, база). Слева — что перерабатываем. Справа — что получаем. Это и есть ICOM.

Если спросят «модель согласована?»
Да. Какие стрелки были у родительского блока, те же стоят на диаграмме-потомке. Новых внешних стрелок нет.

Чего в модели нарочно нет
Отчётов, почты, отмены и переноса брони, отдельного администратора внутри системы. Это другие задачи. Здесь только бронирование, поэтому схему можно рассказать за минуту.
"""
    path = ROOT / "как_рассказать.txt"
    path.write_text(text, encoding="utf-8")
    return path


def main():
    DIAG.mkdir(parents=True, exist_ok=True)
    a0 = draw_a0_context()
    decomp = draw_a0()
    a2 = draw_a2()
    doc = build_doc(a0, decomp, a2)
    speech = build_speech()
    print(doc)
    print(speech)
    print(a0)
    print(decomp)
    print(a2)


if __name__ == "__main__":
    main()
