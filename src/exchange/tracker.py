"""The outreach workbook. Type in the yellow cells; dates, scores and results are formulas."""
from __future__ import annotations

from pathlib import Path

STATUS = ["New", "Contacted", "Talking", "Demo booked", "Not now", "Not a fit"]
RESULT = ["No answer", "Answered: call back", "Answered: no", "Demo booked", "Email sent", "Message sent"]
ASK = [("Calls customers often", "At least 10,000 calls a month?"), ("Has the problem", "Do many customers not pick up?"), ("Right person", "Can this person decide, or bring in who can?"), ("Has a date in mind", "Will they look at it in the next 3 months?")]


def write(rows: list[dict], cfg: dict, path: Path, log_rows: int = 200) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    dark, pale = PatternFill("solid", fgColor="3A1F14"), PatternFill("solid", fgColor="FFF3D1")
    wb, fits = Workbook(), [r for r in rows if r["Lead status"] != "Not a fit"]
    end, days = len(fits) + 1, cfg["outreach"]["days"]
    ws = wb.active
    ws.title = "Leads"
    ws.append(["Company", "Why it fits", "Group", "Status", "Contact name", *(a for a, _ in ASK), "Ready for a demo?", "Tries so far", "Last contact", "Next contact by", "Notes"])
    gaps = ",".join(str(b - a) for a, b in zip(days, days[1:], strict=False))
    for i, r in enumerate(fits, 2):
        ws.append([r["Company"], r["Reason"], r["Group"], STATUS[0], None, None, None, None, None,
                   f'=IF(COUNTIF(F{i}:I{i},"No")>0,"Not yet",IF(COUNTIF(F{i}:I{i},"Yes")=4,"Yes","Ask more"))',
                   f"=COUNTIF('Call log'!$B$2:$B${log_rows + 1},A{i})",
                   f"=IF(K{i}=0,\"\",MAX(INDEX(('Call log'!$B$2:$B${log_rows + 1}=A{i})*'Call log'!$A$2:$A${log_rows + 1},0)))",
                   f'=IF(OR(D{i}="Demo booked",D{i}="Not a fit"),"",IF(K{i}=0,"Start now",IF(K{i}>={len(days)},L{i}+{cfg["outreach"]["rest_days"]},WORKDAY(L{i},CHOOSE(K{i},{gaps})))))', None])
    log = wb.create_sheet("Call log")
    log.append(["Date", "Company", "Try", "Result", "What they said"])
    for i in range(2, log_rows + 2):
        log.cell(i, 3, f'=IF(B{i}="","",COUNTIF(B$2:B{i},B{i}))')
    week = wb.create_sheet("Results")
    week.append(["Try", "Contacts made", "Answered", "Demos booked", "Demos per 100 contacts"])
    span = lambda c: f"'Call log'!${c}$2:${c}${log_rows + 1}"  # noqa: E731
    for k in range(1, 9):
        n = k + 1
        week.append([k, f"=COUNTIF({span('C')},A{n})", f'=COUNTIFS({span("C")},A{n},{span("D")},"Answered*")+D{n}', f'=COUNTIFS({span("C")},A{n},{span("D")},"Demo booked")', f'=IF(B{n}=0,"",100*D{n}/B{n})'])
    week.append(["All", "=SUM(B2:B9)", "=SUM(C2:C9)", "=SUM(D2:D9)", '=IF(B10=0,"",100*D10/B10)'])
    week.append([])
    week.append(["Leads by status", "Count"])
    for k in STATUS[:5]:
        week.append([k, f'=COUNTIF(Leads!D2:D{end},A{week.max_row + 1})'])
    guide = wb.create_sheet("Questions")
    guide.append(["Qualify with", "Ask"])
    for a in ASK:
        guide.append(a)

    def choose(sheet, values, cells):
        d = DataValidation(type="list", formula1=values, allow_blank=True)
        sheet.add_data_validation(d)
        d.add(cells)

    choose(ws, '"' + ",".join(STATUS) + '"', f"D2:D{end}")
    choose(ws, '"Yes,No"', f"F2:I{end}")
    choose(log, f"Leads!$A$2:$A${end}", f"B2:B{log_rows + 1}")
    choose(log, '"' + ",".join(RESULT) + '"', f"D2:D{log_rows + 1}")
    for row in ws.iter_rows(min_row=2, max_row=end):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.column in (4, 5, 6, 7, 8, 9, 14):
                c.fill = pale
            if c.column in (12, 13):
                c.number_format = "dd mmm yyyy"
    for row in log.iter_rows(min_row=2, max_row=log_rows + 1, max_col=5):
        for c in row:
            if c.column != 3:
                c.fill = pale
        row[0].number_format = "dd mmm yyyy"
    for n in range(2, 11):
        week.cell(n, 5).number_format = "0.0"
    for sheet, widths in ((ws, (44, 26, 10, 14, 20, 13, 13, 13, 13, 13, 10, 14, 14, 34)), (log, (14, 44, 7, 20, 50)), (week, (18, 16, 12, 14, 16)), (guide, (26, 48))):
        for col, w in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(col)].width = w
        for c in sheet[1]:
            c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), dark, Alignment(wrap_text=True, vertical="center")
        sheet.freeze_panes = "B2"
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
