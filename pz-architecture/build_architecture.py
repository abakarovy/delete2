#!/usr/bin/env python3
"""Student architecture lab: meeting-room booking. Diagrams + report."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path("/Users/quad/Documents/labi/iimpi/pz-architecture")
DIAG = ROOT / "diagrams"
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONTB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def text_size(fnt, text):
    b = fnt.getbbox(text)
    return b[2] - b[0], b[3] - b[1]


def draw_centered(draw, box, text, fnt, fill="black"):
    x, y, w, h = box
    lines = text.split("\n")
    sizes = [text_size(fnt, line) for line in lines]
    total_h = sum(s[1] for s in sizes) + 4 * (len(lines) - 1)
    cy = y + (h - total_h) / 2
    for line, (lw, lh) in zip(lines, sizes):
        draw.text((x + (w - lw) / 2, cy), line, font=fnt, fill=fill)
        cy += lh + 4


def arrow(draw, start, end, dashed=False):
    if dashed:
        draw_dashed(draw, start, end)
    else:
        draw.line([start, end], fill="black", width=3)
    # arrow head
    x1, y1 = start
    x2, y2 = end
    import math

    ang = math.atan2(y2 - y1, x2 - x1)
    size = 12
    p1 = (x2 - size * math.cos(ang) + size * 0.45 * math.sin(ang),
          y2 - size * math.sin(ang) - size * 0.45 * math.cos(ang))
    p2 = (x2 - size * math.cos(ang) - size * 0.45 * math.sin(ang),
          y2 - size * math.sin(ang) + size * 0.45 * math.cos(ang))
    draw.polygon([end, p1, p2], fill="black")


def draw_dashed(draw, start, end, dash=12, gap=8):
    import math

    x1, y1 = start
    x2, y2 = end
    length = math.hypot(x2 - x1, y2 - y1)
    if length == 0:
        return
    dx, dy = (x2 - x1) / length, (y2 - y1) / length
    dist = 0
    while dist < length:
        n = min(dash, length - dist)
        sx, sy = x1 + dx * dist, y1 + dy * dist
        ex, ey = x1 + dx * (dist + n), y1 + dy * (dist + n)
        draw.line([(sx, sy), (ex, ey)], fill="black", width=3)
        dist += dash + gap


def component_icon(draw, x, y):
    draw.rectangle([x, y, x + 18, y + 14], outline="black", width=2)
    draw.rectangle([x - 6, y + 2, x + 4, y + 6], outline="black", width=2, fill="white")
    draw.rectangle([x - 6, y + 8, x + 4, y + 12], outline="black", width=2, fill="white")


def save(img, name):
    path = DIAG / name
    img.save(path)
    return path


def draw_components():
    W, H = 1500, 820
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    title, body, small = font(30, True), font(22, True), font(18)
    d.text((40, 24), "Диаграмма компонентов. Бронирование переговорных", font=title, fill="black")

    boxes = {
        "ui": (80, 280, 340, 180),
        "book": (560, 280, 380, 180),
        "db": (1100, 280, 320, 180),
    }
    labels = {
        "ui": "Веб-интерфейс\nпринять заявку\nи показать ответ",
        "book": "Сервис бронирования\nпроверить заявку,\nнайти комнату, записать",
        "db": "База данных\nкомнаты, правила,\nброни",
    }
    for key, box in boxes.items():
        x, y, w, h = box
        d.rectangle([x, y, x + w, y + h], outline="black", width=3)
        component_icon(d, x + w - 36, y + 12)
        draw_centered(d, box, labels[key], body)

    # employee
    d.ellipse([150, 80, 210, 140], outline="black", width=3)
    d.line([(180, 140), (180, 190)], fill="black", width=3)
    d.line([(150, 160), (210, 160)], fill="black", width=3)
    d.line([(180, 190), (155, 230)], fill="black", width=3)
    d.line([(180, 190), (205, 230)], fill="black", width=3)
    d.text((230, 140), "Сотрудник", font=body, fill="black")
    arrow(d, (250, 250), (250, 280))
    d.text((270, 248), "заявка / ответ", font=small, fill="black")

    arrow(d, (420, 370), (560, 370), dashed=True)
    d.text((430, 330), "принятая заявка", font=small, fill="black")
    arrow(d, (560, 410), (420, 410), dashed=True)
    d.text((430, 420), "результат", font=small, fill="black")

    arrow(d, (940, 370), (1100, 370), dashed=True)
    d.text((960, 330), "чтение и запись", font=small, fill="black")

    d.text((80, 540), "Пунктир — зависимость: левый компонент пользуется правым.", font=small, fill="black")
    d.text((80, 575), "Веб-интерфейс закрывает функции A1 и A3. Сервис бронирования закрывает A2, A21, A22, A23.", font=small, fill="black")
    d.text((80, 610), "База хранит то, что в IDEF0 было входами и механизмом: комнаты, правила и брони.", font=small, fill="black")
    return save(img, "components.png")


def cube(draw, x, y, w, h, depth=28):
    # front
    draw.rectangle([x, y, x + w, y + h], outline="black", width=3, fill="white")
    # top
    draw.polygon([(x, y), (x + depth, y - depth), (x + w + depth, y - depth), (x + w, y)], outline="black")
    draw.line([(x, y), (x + depth, y - depth), (x + w + depth, y - depth), (x + w, y)], fill="black", width=3)
    # side
    draw.polygon([(x + w, y), (x + w + depth, y - depth), (x + w + depth, y + h - depth), (x + w, y + h)], outline="black")
    draw.line([(x + w, y), (x + w + depth, y - depth), (x + w + depth, y + h - depth), (x + w, y + h)], fill="black", width=3)


def draw_deployment():
    W, H = 1500, 860
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    title, body, small = font(30, True), font(22, True), font(18)
    d.text((40, 24), "Диаграмма развёртывания. Бронирование переговорных", font=title, fill="black")

    cube(d, 80, 280, 340, 220)
    draw_centered(d, (80, 280, 340, 220), "Компьютер сотрудника\n\nбраузер", body)

    cube(d, 560, 280, 360, 220)
    draw_centered(d, (560, 280, 360, 220), "Сервер приложения\n\nвеб-интерфейс\nсервис бронирования", body)

    cube(d, 1060, 280, 340, 220)
    draw_centered(d, (1060, 280, 340, 220), "Сервер базы данных\n\nкомнаты, правила,\nброни", body)

    arrow(d, (420, 390), (560, 390))
    d.text((430, 350), "HTTPS", font=small, fill="black")
    arrow(d, (920, 390), (1060, 390))
    d.text((940, 350), "SQL", font=small, fill="black")

    d.text((80, 580), "Сотрудник работает только с браузером. Бизнес-логика стоит на сервере приложения.", font=small, fill="black")
    d.text((80, 615), "База вынесена на отдельный узел, чтобы комнаты и брони не жили внутри сайта.", font=small, fill="black")
    d.text((80, 650), "Для учебной системы этого достаточно. Отдельный сервер почты и мобильное приложение не нужны.", font=small, fill="black")
    return save(img, "deployment.png")


def draw_sequence_success():
    return draw_sequence(
        "Последовательность: успешное бронирование",
        [
            ("Сотрудник", "Веб-интерфейс", "заполняет заявку"),
            ("Веб-интерфейс", "Сервис бронирования", "передаёт заявку"),
            ("Сервис бронирования", "База данных", "читает правила и комнаты"),
            ("База данных", "Сервис бронирования", "данные найдены"),
            ("Сервис бронирования", "База данных", "записывает бронь"),
            ("База данных", "Сервис бронирования", "бронь сохранена"),
            ("Сервис бронирования", "Веб-интерфейс", "подтверждение"),
            ("Веб-интерфейс", "Сотрудник", "показывает номер брони"),
        ],
        "sequence-ok.png",
    )


def draw_sequence_fail():
    return draw_sequence(
        "Последовательность: отказ, нет свободной комнаты",
        [
            ("Сотрудник", "Веб-интерфейс", "заполняет заявку"),
            ("Веб-интерфейс", "Сервис бронирования", "передаёт заявку"),
            ("Сервис бронирования", "База данных", "читает правила и комнаты"),
            ("База данных", "Сервис бронирования", "свободной комнаты нет"),
            ("Сервис бронирования", "Веб-интерфейс", "отказ с причиной"),
            ("Веб-интерфейс", "Сотрудник", "показывает отказ"),
        ],
        "sequence-fail.png",
        note="Запись брони не выполняется. Это тот же выход «результат бронирования», только с причиной отказа.",
    )


def draw_sequence(title, messages, filename, note=None):
    actors = ["Сотрудник", "Веб-интерфейс", "Сервис бронирования", "База данных"]
    W, H = 1500, 980 if note else 920
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    title_f, body, small = font(28, True), font(18, True), font(16)
    d.text((40, 24), title, font=title_f, fill="black")

    xs = [180, 520, 900, 1260]
    top = 90
    bottom = 820 if note else 780
    for x, name in zip(xs, actors):
        tw, th = text_size(body, name)
        d.rectangle([x - 110, top, x + 110, top + 50], outline="black", width=3)
        d.text((x - tw / 2, top + 14), name, font=body, fill="black")
        # dashed lifeline
        y = top + 50
        while y < bottom:
            d.line([(x, y), (x, min(y + 10, bottom))], fill="black", width=2)
            y += 18

    y = 180
    index = {name: x for name, x in zip(actors, xs)}
    for src, dst, text in messages:
        x1, x2 = index[src], index[dst]
        arrow(d, (x1, y), (x2, y))
        tw, _ = text_size(small, text)
        d.text(((x1 + x2) / 2 - tw / 2, y - 24), text, font=small, fill="black")
        y += 70

    if note:
        d.text((40, 860), note, font=small, fill="black")
    return save(img, filename)


def set_run_font(run, size=14, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def add_p(doc, text, bold=False, center=False, size=14, space_after=8, first_line=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    if first_line and not center:
        p.paragraph_format.first_line_indent = Cm(1.25)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p


def add_h(doc, text):
    add_p(doc, text, bold=True, size=14, space_after=8, first_line=False)


def shade(cell, color="D9E2F3"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(h)
        set_run_font(run, size=12, bold=True)
        shade(cell)
    for r, row in enumerate(rows, start=1):
        for c, value in enumerate(row):
            cell = table.rows[r].cells[c]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(value)
            set_run_font(run, size=12)
    for row in table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return table


def add_picture(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(16.5))
    add_p(doc, caption, center=True, size=12, first_line=False, space_after=10)


def build_doc(comp, deploy, seq_ok, seq_fail):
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
        "Архитектура системы бронирования\nпереговорных комнат",
        bold=True,
        center=True,
        size=16,
        space_after=10,
        first_line=False,
    )

    add_h(doc, "1. Откуда взялась архитектура")
    add_p(
        doc,
        "В прошлой работе система бронирования была разобрана методом IDEF0. На диаграмме A0 получились три функции: принять заявку, забронировать комнату и сообщить результат. Блок бронирования раскрывался ещё на три шага: проверить заявку, найти свободную комнату и записать результат.",
    )
    add_p(
        doc,
        "Здесь эти функции собраны в программные компоненты. Сотрудник по-прежнему снаружи: он подаёт заявку на сайте и читает ответ. Отмена брони, почта и отчёты в работу не входят.",
    )

    add_h(doc, "2. Выбор архитектуры")
    add_p(
        doc,
        "Выбрана клиент-серверная архитектура с одним приложением и отдельной базой данных. Это не микросервисы: система маленькая, сценарий один, нагрузка учебная.",
    )
    add_p(
        doc,
        "Почему так. Сайт нужен сотруднику на любом рабочем компьютере, поэтому клиент — браузер. Правила и брони нельзя хранить только в браузере, поэтому есть сервер и база. Дробить систему на много сервисов незачем: проверка заявки, поиск комнаты и запись брони всегда идут вместе.",
    )

    add_h(doc, "3. Компоненты")
    add_table(
        doc,
        ["Компонент", "Какие функции закрывает", "Что делает"],
        [
            ["Веб-интерфейс", "A1, A3", "Принимает заявку с формы и показывает ответ"],
            ["Сервис бронирования", "A2, A21, A22, A23", "Проверяет заявку, ищет комнату, пишет бронь или отказ"],
            ["База данных", "механизм A2", "Хранит комнаты, правила и брони"],
        ],
        [4.5, 4.5, 8.5],
    )
    add_p(
        doc,
        "Веб-интерфейс не решает, свободна ли комната. Он только передаёт заявку сервису и показывает готовый результат. Сервис бронирования не рисует страницу. База не принимает решений: она хранит данные и отдаёт их по запросу.",
    )
    add_p(
        doc,
        "Связи простые. Сотрудник работает с веб-интерфейсом. Веб-интерфейс зависит от сервиса бронирования. Сервис зависит от базы. Обратных зависимостей нет.",
    )

    add_h(doc, "4. Диаграмма компонентов")
    add_picture(doc, comp, "Рисунок 1 — Диаграмма компонентов")
    add_p(
        doc,
        "На диаграмме три компонента и внешний сотрудник. Пунктирные стрелки показывают, кто от кого зависит. Веб-интерфейс зависит от сервиса, сервис зависит от базы.",
    )

    add_h(doc, "5. Диаграмма развёртывания")
    add_picture(doc, deploy, "Рисунок 2 — Диаграмма развёртывания")
    add_table(
        doc,
        ["Узел", "Что на нём стоит", "Связь"],
        [
            ["Компьютер сотрудника", "браузер", "HTTPS к серверу приложения"],
            ["Сервер приложения", "веб-интерфейс и сервис бронирования", "SQL к серверу базы"],
            ["Сервер базы данных", "комнаты, правила, брони", "принимает запросы приложения"],
        ],
        [5.0, 7.0, 5.5],
    )
    add_p(
        doc,
        "Для маленькой организации базу можно поставить на тот же сервер, что и приложение. На схеме узлы разделены, чтобы было видно: данные живут отдельно от страницы.",
    )

    add_h(doc, "6. Диаграммы последовательностей")
    add_p(doc, "Главный сценарий — сотрудник бронирует свободную комнату.")
    add_picture(doc, seq_ok, "Рисунок 3 — Успешное бронирование")
    add_p(
        doc,
        "Сотрудник заполняет форму. Сайт передаёт заявку сервису. Сервис читает правила и комнаты, записывает бронь и возвращает подтверждение. Сайт показывает номер брони.",
    )
    add_p(doc, "Второй сценарий — отказ. Комнаты на это время нет.")
    add_picture(doc, seq_fail, "Рисунок 4 — Отказ в бронировании")
    add_p(
        doc,
        "Проверка доходит до поиска комнаты, свободной нет, запись брони не делается. Сотрудник видит отказ с причиной. Отдельной системы для отказа нет: это тот же ответ, только отрицательный.",
    )

    add_h(doc, "7. Техническое описание")
    add_p(
        doc,
        "Система состоит из браузерного клиента, серверного приложения и базы данных. Приложение принимает HTTP-запрос с заявкой, вызывает сервис бронирования и возвращает HTML-страницу с ответом.",
    )
    add_p(
        doc,
        "В базе три группы данных. Комнаты: номер, вместимость, оборудование. Правила: максимальная длительность, на сколько дней вперёд можно бронировать, кому это разрешено. Брони: сотрудник, комната, дата, время начала и окончания.",
    )
    add_p(
        doc,
        "Сервис бронирования работает так. Сначала проверяет, что поля заполнены и сотрудник имеет право бронировать. Потом ищет свободную комнату нужной вместимости. Если комната есть, пишет бронь. Если нет или заявка неверная, готовит отказ. Веб-интерфейс этот результат только показывает.",
    )

    add_h(doc, "8. Руководство по интеграции")
    add_p(doc, "Компоненты стыкуются тремя простыми договорами.")
    add_table(
        doc,
        ["Откуда", "Куда", "Что передаётся"],
        [
            ["Браузер", "Веб-интерфейс", "дата, время, число участников, кто бронирует"],
            ["Веб-интерфейс", "Сервис бронирования", "принятая заявка"],
            ["Сервис бронирования", "База данных", "запрос комнат и правил; запись брони"],
            ["Сервис бронирования", "Веб-интерфейс", "подтверждение или отказ с причиной"],
            ["Веб-интерфейс", "Браузер", "страница с ответом сотруднику"],
        ],
        [5.0, 5.5, 7.0],
    )
    add_p(
        doc,
        "Если меняется форма сайта, сервис можно не трогать, пока поля заявки те же. Если меняется таблица броней, править нужно сервис и базу, а страницу ответа можно оставить. Так компоненты остаются слабо связанными.",
    )

    add_h(doc, "9. План развёртывания")
    add_p(doc, "Порядок для учебной или небольшой рабочей установки такой.")
    add_p(doc, "1. Подготовить сервер базы данных и создать таблицы комнат, правил и броней.", first_line=False)
    add_p(doc, "2. Заполнить справочник комнат и правила бронирования.", first_line=False)
    add_p(doc, "3. На сервере приложения установить среду выполнения и само приложение.", first_line=False)
    add_p(doc, "4. Прописать в приложении адрес базы, логин и пароль.", first_line=False)
    add_p(doc, "5. Открыть сайт по HTTPS и проверить два сценария: успешная бронь и отказ.", first_line=False)
    add_p(doc, "6. Если проверка не прошла, откатить приложение на предыдущую копию. Базу при этом не удалять.", first_line=False)
    add_p(
        doc,
        "После запуска достаточно следить, что сайт открывается, база отвечает и в журнале нет ошибок записи брони.",
    )

    add_h(doc, "10. Вывод")
    add_p(
        doc,
        "Функции из IDEF0 перенесены в три компонента: сайт, сервис бронирования и база. Выбрана клиент-серверная схема, потому что система маленькая и один сценарий. Диаграммы показывают состав, размещение по узлам и два понятных сценария: успех и отказ. По этой документации можно объяснить архитектуру за несколько минут и потом уже писать программу.",
    )

    out = ROOT / "Отчет_архитектура_бронирование.docx"
    doc.save(out)
    return out


def build_speech():
    text = """Как рассказать архитектуру

Одно предложение
Система бронирует переговорную: сайт принимает заявку, сервис решает, можно ли занять комнату, база хранит комнаты и брони.

Дальше по диаграммам

1. Компоненты — три прямоугольника.
   Веб-интерфейс принимает заявку и показывает ответ. Это бывшие A1 и A3.
   Сервис бронирования проверяет заявку, ищет комнату и пишет результат. Это бывший A2.
   База хранит комнаты, правила и брони.

2. Почему клиент-сервер, а не микросервисы.
   Система маленькая, сценарий один. Дробить нечего.

3. Развёртывание — три узла.
   Компьютер сотрудника с браузером.
   Сервер приложения, где сайт и сервис.
   Сервер базы.

4. Последовательности две.
   Успех: заявка, проверка, запись, подтверждение.
   Отказ: заявка, проверка, свободной комнаты нет, запись не делается.

Если спросят «где отказ?»
Отказ — обычный ответ сервиса, только с причиной. Отдельного компонента для отказа нет.
"""
    path = ROOT / "как_рассказать.txt"
    path.write_text(text, encoding="utf-8")
    return path


def main():
    DIAG.mkdir(parents=True, exist_ok=True)
    comp = draw_components()
    deploy = draw_deployment()
    seq_ok = draw_sequence_success()
    seq_fail = draw_sequence_fail()
    doc = build_doc(comp, deploy, seq_ok, seq_fail)
    speech = build_speech()
    print(doc)
    print(speech)
    print(comp)
    print(deploy)
    print(seq_ok)
    print(seq_fail)


if __name__ == "__main__":
    main()
