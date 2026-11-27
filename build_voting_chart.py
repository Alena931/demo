#!/usr/bin/env python3
"""Simple Excel: voting results table + bar chart. Reserve only as a footnote."""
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

FONT = Font(name="Times New Roman", size=11)
FONT_BOLD = Font(name="Times New Roman", size=11, bold=True)
FONT_TITLE = Font(name="Times New Roman", size=14, bold=True)
FONT_NOTE = Font(name="Times New Roman", size=10, italic=True, color="666666")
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

# Only what is on the screenshots — main ranking, no reserve rows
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

    ws["A2"] = "Чем больше голосов — тем выше приоритет."
    ws["A2"].font = FONT
    ws.merge_cells("A2:E2")

    headers = ["Место", "Мероприятие", "Голосов", "Кто голосовал", "Комментарий"]
    for i, h in enumerate(headers, 1):
        cell = ws.cell(4, i, h)
        cell.font = FONT_BOLD
        cell.fill = FILL_TEAL
        cell.alignment = CENTER
        cell.border = THIN

    # Chart helpers (short name + votes)
    ws["G4"] = "Мероприятие"
    ws["H4"] = "Голосов"
    for col in (7, 8):
        ws.cell(4, col).font = FONT_BOLD
        ws.cell(4, col).fill = FILL_TEAL

    for i, (votes, name, who, note) in enumerate(MAIN, start=1):
        row = 4 + i
        ws.cell(row, 1, i).font = FONT_BOLD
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

        short = name if len(name) <= 36 else name[:33] + "…"
        ws.cell(row, 7, short).font = FONT
        ws.cell(row, 8, votes).font = FONT
        ws.row_dimensions[row].height = 22

    last_main = 4 + len(MAIN)  # row 15

    # Footnote about reserve — not in the table/chart
    note_row = last_main + 2
    ws.cell(
        note_row,
        1,
        "Примечание. В резерве (по одному упоминанию от Коллеги 1, в диаграмму не входят): "
        "Retail Show Central Asia; Central Asia Retail Week.",
    ).font = FONT_NOTE
    ws.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=5)
    ws.row_dimensions[note_row].height = 32
    ws.cell(note_row, 1).alignment = WRAP

    # Colour key under the note (compact, as on the screenshot idea)
    legend_row = note_row + 2
    ws.cell(legend_row, 1, "Как читать цвета").font = FONT_BOLD
    for j, (text, fill) in enumerate(
        [
            ("4 голоса", FILL_GREEN),
            ("3 голоса", FILL_TEAL),
            ("2 голоса", FILL_YELLOW),
            ("1 голос", FILL_ORANGE),
        ],
        start=1,
    ):
        r = legend_row + j
        ws.cell(r, 1, text).font = FONT
        for c in range(1, 3):
            ws.cell(r, c).fill = fill
            ws.cell(r, c).border = THIN

    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 42
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 28
    ws.column_dimensions["G"].width = 36
    ws.column_dimensions["H"].width = 10

    # Horizontal bar chart — values only on labels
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
    chart.dataLabels.showCatName = False
    chart.dataLabels.showSerName = False
    chart.series[0].graphicalProperties.solidFill = "A2C4C9"

    # Place chart below legend
    ws.add_chart(chart, "A25")

    ws["G3"] = "← служебные данные для диаграммы"
    ws["G3"].font = Font(name="Times New Roman", size=9, italic=True, color="888888")

    ws.freeze_panes = "A5"
    ws.sheet_view.showGridLines = False

    OUT.parent.mkdir(parents=True, exist_ok=True)
    ART.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    ART.write_bytes(OUT.read_bytes())
    print("saved", OUT)
    print("artifact", ART)


if __name__ == "__main__":
    main()
