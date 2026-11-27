#!/usr/bin/env python3
"""Simple Excel chart: voting results for 2027 events."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

OUT = Path("/agent/repos/demo/Golosa_meropriyatiya.xlsx")
ART = Path("/opt/cursor/artifacts/Golosa_meropriyatiya.xlsx")

TEAL = "A2C4C9"
GREEN = "D9EAD3"
YELLOW = "FFF2CC"
ORANGE = "FCE5CD"
PINK = "F4CCCC"
WHITE = "FFFFFF"
LINK = "0563C1"

FONT = Font(name="Times New Roman", size=11)
FONT_BOLD = Font(name="Times New Roman", size=11, bold=True)
FONT_TITLE = Font(name="Times New Roman", size=14, bold=True)
FONT_H = Font(name="Times New Roman", size=11, bold=True)
WRAP = Alignment(wrap_text=True, vertical="center", horizontal="left")
CENTER = Alignment(wrap_text=True, vertical="center", horizontal="center")
THIN = Border(
    left=Side(style="thin", color="D0D0D0"),
    right=Side(style="thin", color="D0D0D0"),
    top=Side(style="thin", color="D0D0D0"),
    bottom=Side(style="thin", color="D0D0D0"),
)
FILL_TEAL = PatternFill("solid", fgColor=TEAL)
FILL_GREEN = PatternFill("solid", fgColor=GREEN)
FILL_YELLOW = PatternFill("solid", fgColor=YELLOW)
FILL_ORANGE = PatternFill("solid", fgColor=ORANGE)
FILL_PINK = PatternFill("solid", fgColor=PINK)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)

# Ranked main votes (descending)
MAIN = [
    (4, "CatMan Belarus", "Коллеги 1, 2, 3, 5", "Абсолютный лидер"),
    (3, "ICTWEEK Uzbekistan", "Коллеги 1, 2, 5", ""),
    (3, "Конвент «Мир торговли»", "Коллеги 1, 3, 5", ""),
    (3, "Неделя Российского Ритейла", "Коллеги 2, 3, 5", ""),
    (2, "DIY&Household Retail Summit 2027", "Коллеги 2, 3", ""),
    (2, "Russian Retail Show 2026", "Коллеги 3, 5", ""),
    (2, "Зелёный Крест (фарма)", "Коллеги 4, 5", ""),
    (1, "GITEX AI Kazakhstan", "Коллега 1", "Основной список, 1 голос"),
    (1, "Digital Uzbekistan", "Коллега 1", "Основной список, 1 голос"),
    (1, "BI TECH", "Коллега 2", "Основной список, 1 голос"),
    (1, "Мероприятие под эгидой Ритейл Тех Шоу", "Коллега 5", "Основной список, 1 голос"),
]

RESERVE = [
    (1, "Retail Show Central Asia", "Коллега 1", "Резерв"),
    (1, "Central Asia Retail Week", "Коллега 1", "Резерв"),
]


def style_range(ws, r1, r2, c1, c2, fill=None, font=None, align=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            if fill:
                cell.fill = fill
            if font:
                cell.font = font
            if align:
                cell.alignment = align
            cell.border = THIN


def fill_for_votes(n):
    if n >= 4:
        return FILL_GREEN
    if n == 3:
        return FILL_TEAL
    if n == 2:
        return FILL_YELLOW
    return FILL_ORANGE


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "Голосование"

    ws["A1"] = "Итоги голосования за участие в мероприятиях"
    ws["A1"].font = FONT_TITLE
    ws.merge_cells("A1:E1")
    ws.row_dimensions[1].height = 28

    ws["A2"] = "Чем больше голосов — тем выше приоритет. Резерв внизу отдельной строкой."
    ws["A2"].font = FONT
    ws.merge_cells("A2:E2")

    headers = ["Место", "Мероприятие", "Голосов", "Кто голосовал", "Комментарий"]
    for i, h in enumerate(headers, 1):
        cell = ws.cell(4, i, h)
        cell.font = FONT_H
        cell.fill = FILL_TEAL
        cell.alignment = CENTER
        cell.border = THIN

    # Chart data block (short names + votes) — columns G-H for clean chart
    ws["G4"] = "Мероприятие"
    ws["H4"] = "Голосов"
    ws["G4"].font = FONT_H
    ws["H4"].font = FONT_H
    ws["G4"].fill = FILL_TEAL
    ws["H4"].fill = FILL_TEAL

    place = 1
    row = 5
    for votes, name, who, note in MAIN:
        ws.cell(row, 1, place).font = FONT_BOLD
        ws.cell(row, 1).alignment = CENTER
        ws.cell(row, 2, name).font = FONT_BOLD if votes >= 3 else FONT
        ws.cell(row, 2).alignment = WRAP
        ws.cell(row, 3, votes).font = FONT_BOLD
        ws.cell(row, 3).alignment = CENTER
        ws.cell(row, 4, who).font = FONT
        ws.cell(row, 4).alignment = WRAP
        ws.cell(row, 5, note).font = FONT
        ws.cell(row, 5).alignment = WRAP
        fill = fill_for_votes(votes)
        for c in range(1, 6):
            ws.cell(row, c).fill = fill
            ws.cell(row, c).border = THIN

        # Short label for chart (truncate long names)
        short = name if len(name) <= 36 else name[:33] + "…"
        ws.cell(row, 7, short).font = FONT
        ws.cell(row, 8, votes).font = FONT
        place += 1
        row += 1

    last_main = row - 1

    # Reserve section
    row += 1
    ws.cell(row, 1, "Резерв (упомянуты по одному разу, Коллега 1)").font = FONT_BOLD
    ws.cell(row, 1).fill = FILL_PINK
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=5)
    for c in range(1, 6):
        ws.cell(row, c).fill = FILL_PINK
        ws.cell(row, c).border = THIN
        ws.cell(row, c).font = FONT_BOLD
    row += 1

    for votes, name, who, note in RESERVE:
        ws.cell(row, 1, "—").font = FONT
        ws.cell(row, 1).alignment = CENTER
        ws.cell(row, 2, name).font = FONT
        ws.cell(row, 2).alignment = WRAP
        ws.cell(row, 3, votes).font = FONT
        ws.cell(row, 3).alignment = CENTER
        ws.cell(row, 4, who).font = FONT
        ws.cell(row, 5, note).font = FONT
        for c in range(1, 6):
            ws.cell(row, c).fill = FILL_PINK
            ws.cell(row, c).border = THIN
            ws.cell(row, c).alignment = WRAP if c in (2, 4, 5) else CENTER
        row += 1

    # Legend
    row += 1
    legend_start = row
    ws.cell(row, 1, "Как читать цвета").font = FONT_BOLD
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
    row += 1
    for text, fill in [
        ("4 голоса — лидер", FILL_GREEN),
        ("3 голоса", FILL_TEAL),
        ("2 голоса", FILL_YELLOW),
        ("1 голос (основной список)", FILL_ORANGE),
        ("Резерв", FILL_PINK),
    ]:
        ws.cell(row, 1, text).font = FONT
        for c in range(1, 4):
            ws.cell(row, c).fill = fill
            ws.cell(row, c).border = THIN
        row += 1

    # Column widths
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 42
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 28
    ws.column_dimensions["G"].width = 36
    ws.column_dimensions["H"].width = 10
    for r in range(5, last_main + 1):
        ws.row_dimensions[r].height = 22

    # Horizontal bar chart
    chart = BarChart()
    chart.type = "bar"
    chart.style = 10
    chart.title = "Голоса за мероприятия"
    chart.y_axis.title = None
    chart.x_axis.title = "Голосов"
    chart.legend = None

    data = Reference(ws, min_col=8, min_row=4, max_row=last_main)
    cats = Reference(ws, min_col=7, min_row=5, max_row=last_main)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.shape = 4
    chart.width = 18
    chart.height = 12
    chart.dataLabels = DataLabelList()
    chart.dataLabels.showVal = True

    chart.series[0].graphicalProperties.solidFill = "A2C4C9"

    ws.add_chart(chart, "A22")

    # Hide helper columns used only for chart categories (optional: leave visible but far)
    # Keep G-H visible under the chart area? Better hide them from print view by moving off
    # Actually leave them — or put note. User may find them confusing. Move chart data to sheet 2.

    # Second sheet: raw numbers only (for those who want to rebuild chart)
    ws2 = wb.create_sheet("Данные для диаграммы")
    ws2["A1"] = "Мероприятие"
    ws2["B1"] = "Голосов"
    ws2["A1"].font = FONT_H
    ws2["B1"].font = FONT_H
    ws2["A1"].fill = FILL_TEAL
    ws2["B1"].fill = FILL_TEAL
    for i, (votes, name, who, note) in enumerate(MAIN, 2):
        ws2.cell(i, 1, name).font = FONT
        ws2.cell(i, 2, votes).font = FONT
        ws2.cell(i, 1).border = THIN
        ws2.cell(i, 2).border = THIN
        ws2.cell(i, 1).fill = fill_for_votes(votes)
        ws2.cell(i, 2).fill = fill_for_votes(votes)
    for i, (votes, name, who, note) in enumerate(RESERVE, len(MAIN) + 2):
        ws2.cell(i, 1, name + " (резерв)").font = FONT
        ws2.cell(i, 2, votes).font = FONT
        ws2.cell(i, 1).fill = FILL_PINK
        ws2.cell(i, 2).fill = FILL_PINK
        ws2.cell(i, 1).border = THIN
        ws2.cell(i, 2).border = THIN
    ws2.column_dimensions["A"].width = 45
    ws2.column_dimensions["B"].width = 12

    # Third sheet: who voted for what (matrix-ish list)
    ws3 = wb.create_sheet("Кто за что")
    ws3["A1"] = "Кто голосовал и за какие мероприятия"
    ws3["A1"].font = FONT_TITLE
    ws3.merge_cells("A1:B1")
    by_person = {
        "Коллега 1": [
            "CatMan Belarus",
            "ICTWEEK Uzbekistan",
            "Конвент «Мир торговли»",
            "GITEX AI Kazakhstan",
            "Digital Uzbekistan",
            "Retail Show Central Asia (резерв)",
            "Central Asia Retail Week (резерв)",
        ],
        "Коллега 2": [
            "CatMan Belarus",
            "ICTWEEK Uzbekistan",
            "Неделя Российского Ритейла",
            "DIY&Household Retail Summit 2027",
            "BI TECH",
        ],
        "Коллега 3": [
            "CatMan Belarus",
            "Конвент «Мир торговли»",
            "Неделя Российского Ритейла",
            "DIY&Household Retail Summit 2027",
            "Russian Retail Show 2026",
        ],
        "Коллега 4": ["Зелёный Крест (фарма)"],
        "Коллега 5": [
            "CatMan Belarus",
            "ICTWEEK Uzbekistan",
            "Конвент «Мир торговли»",
            "Неделя Российского Ритейла",
            "Russian Retail Show 2026",
            "Зелёный Крест (фарма)",
            "Мероприятие под эгидой Ритейл Тех Шоу",
        ],
    }
    ws3["A3"] = "Коллега"
    ws3["B3"] = "За что голосовал(а)"
    ws3["A3"].font = FONT_H
    ws3["B3"].font = FONT_H
    ws3["A3"].fill = FILL_TEAL
    ws3["B3"].fill = FILL_TEAL
    r = 4
    for person, events in by_person.items():
        ws3.cell(r, 1, person).font = FONT_BOLD
        ws3.cell(r, 1).alignment = Alignment(vertical="top", wrap_text=True)
        ws3.cell(r, 2, "\n".join("• " + e for e in events)).font = FONT
        ws3.cell(r, 2).alignment = WRAP
        ws3.row_dimensions[r].height = 18 + 14 * len(events)
        for c in range(1, 3):
            ws3.cell(r, c).border = THIN
        r += 1
    ws3.column_dimensions["A"].width = 14
    ws3.column_dimensions["B"].width = 48

    ws.freeze_panes = "A5"
    ws.sheet_view.showGridLines = False
    ws2.sheet_view.showGridLines = False
    ws3.sheet_view.showGridLines = False

    # Clear unused imports path - remove G/H helper note for user
    ws["G3"] = "← служебные данные для диаграммы"
    ws["G3"].font = Font(name="Times New Roman", size=9, italic=True, color="888888")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    ART.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    ART.write_bytes(OUT.read_bytes())
    print("saved", OUT)
    print("artifact", ART)


if __name__ == "__main__":
    main()
