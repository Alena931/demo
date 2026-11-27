#!/usr/bin/env python3
"""Voting Excel: place / event / votes table + bar chart with event names on axis."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.data_source import AxDataSource, StrRef
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import SeriesLabel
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

MAIN = [
    (4, "CatMan Belarus"),
    (3, "ICTWEEK Uzbekistan"),
    (3, "Конвент «Мир торговли»"),
    (3, "Неделя Российского Ритейла"),
    (2, "DIY&Household Retail Summit 2027"),
    (2, "Russian Retail Show 2026"),
    (2, "Зелёный Крест (фарма)"),
    (1, "GITEX AI Kazakhstan"),
    (1, "Digital Uzbekistan"),
    (1, "BI TECH"),
    (1, "Мероприятие под эгидой Ритейл Тех Шоу"),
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
    ws.merge_cells("A1:C1")
    ws.row_dimensions[1].height = 28

    ws["A2"] = "Чем больше голосов — тем выше приоритет."
    ws["A2"].font = FONT
    ws.merge_cells("A2:C2")

    for i, h in enumerate(["Место", "Мероприятие", "Голосов"], 1):
        cell = ws.cell(4, i, h)
        cell.font = FONT_BOLD
        cell.fill = FILL_TEAL
        cell.alignment = CENTER
        cell.border = THIN

    for i, (votes, name) in enumerate(MAIN, start=1):
        row = 4 + i
        ws.cell(row, 1, i).font = FONT_BOLD
        ws.cell(row, 1).alignment = CENTER
        ws.cell(row, 2, name).font = FONT_BOLD if votes >= 3 else FONT
        ws.cell(row, 2).alignment = WRAP
        ws.cell(row, 3, votes).font = FONT_BOLD
        ws.cell(row, 3).alignment = CENTER
        fill = fill_for_votes(votes)
        for c in range(1, 4):
            ws.cell(row, c).fill = fill
            ws.cell(row, c).border = THIN
        ws.row_dimensions[row].height = 22

    last_main = 4 + len(MAIN)  # 15

    note_row = last_main + 2
    ws.cell(
        note_row,
        1,
        "Примечание. В резерве (по одному упоминанию от Коллеги 1, в диаграмму не входят): "
        "Retail Show Central Asia; Central Asia Retail Week.",
    ).font = FONT_NOTE
    ws.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=3)
    ws.row_dimensions[note_row].height = 32
    ws.cell(note_row, 1).alignment = WRAP

    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 44
    ws.column_dimensions["C"].width = 12

    # Chart from the visible table: category = event name (col B), values = votes (col C)
    chart = BarChart()
    chart.type = "bar"
    chart.style = 10
    chart.title = "Голоса за мероприятия"
    chart.y_axis.title = None
    chart.x_axis.title = None
    chart.legend = None

    data = Reference(ws, min_col=3, min_row=4, max_row=last_main)
    chart.add_data(data, titles_from_data=True)
    chart.shape = 4
    chart.width = 20
    chart.height = 14

    # Only the number on the bar; event names on the category axis (left of bars)
    chart.dataLabels = DataLabelList()
    chart.dataLabels.showVal = True
    chart.dataLabels.showCatName = False
    chart.dataLabels.showSerName = False

    series = chart.series[0]
    series.graphicalProperties.solidFill = "A2C4C9"
    series.title = SeriesLabel(v="Голосов")
    # Force string categories so Excel shows event names, not empty/numeric axis
    series.cat = AxDataSource(strRef=StrRef(f"'{ws.title}'!$B$5:$B${last_main}"))

    chart.y_axis.scaling.orientation = "maxMin"  # leader at top
    chart.y_axis.tickLblPos = "nextTo"
    chart.y_axis.delete = False

    ws.add_chart(chart, "A20")

    ws.freeze_panes = "A5"
    ws.sheet_view.showGridLines = False

    OUT.parent.mkdir(parents=True, exist_ok=True)
    ART.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    ART.write_bytes(OUT.read_bytes())
    print("saved", OUT)


if __name__ == "__main__":
    main()
