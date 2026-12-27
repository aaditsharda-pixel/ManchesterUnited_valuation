"""
Build the Manchester United plc valuation workbook.

Every computed cell is a live Excel formula referencing the Assumptions
tab, so the model recalculates when any driver is changed.

Colour convention (standard financial modelling):
    blue   = hardcoded input / scenario lever
    black  = formula on the same sheet
    green  = link to another sheet
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DATA = "/home/claude/manu_project/data"
OUT = "/home/claude/manu_project/output/Manchester_United_Valuation_Model.xlsx"

# ---- styling ---------------------------------------------------------
FONT = "Arial"
BLUE = Font(name=FONT, size=10, color="0000FF")
BLACK = Font(name=FONT, size=10, color="000000")
GREEN = Font(name=FONT, size=10, color="008000")
BOLD = Font(name=FONT, size=10, bold=True)
TITLE = Font(name=FONT, size=14, bold=True, color="FFFFFF")
HDR = Font(name=FONT, size=10, bold=True, color="FFFFFF")
SUBHDR = Font(name=FONT, size=10, bold=True, color="C00000")
ITAL = Font(name=FONT, size=9, italic=True, color="595959")

NAVY = PatternFill("solid", fgColor="1F3864")
RED_FILL = PatternFill("solid", fgColor="C00000")
GREY = PatternFill("solid", fgColor="F2F2F2")
YELLOW = PatternFill("solid", fgColor="FFFF00")

THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
TOPLINE = Border(top=Side(style="thin", color="000000"))

CUR = '$#,##0;($#,##0);-'
CUR1 = '$#,##0.0;($#,##0.0);-'
GBP = '£#,##0;(£#,##0);-'
GBP1 = '£#,##0.0;(£#,##0.0);-'
PCT = '0.0%'
PCT2 = '0.00%'
MULT = '0.0x'
NUM = '#,##0'
NUM2 = '#,##0.00'

wb = Workbook()


def sheet(name, widths, title=None):
    ws = wb.create_sheet(name)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.sheet_view.showGridLines = False
    if title:
        ws["A1"] = title
        ws["A1"].font = TITLE
        ws["A1"].fill = NAVY
        for c in range(1, len(widths) + 1):
            ws.cell(row=1, column=c).fill = NAVY
        ws.row_dimensions[1].height = 22
    return ws


def put(ws, ref, value, font=BLACK, fmt=None, fill=None, align=None, border=None):
    c = ws[ref]
    c.value = value
    c.font = font
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if align:
        c.alignment = Alignment(horizontal=align)
    if border:
        c.border = border
    return c


def section(ws, row, text, width):
    ws.cell(row=row, column=1, value=text).font = HDR
    for c in range(1, width + 1):
        ws.cell(row=row, column=c).fill = RED_FILL
        ws.cell(row=row, column=c).font = HDR


# ======================================================================
# COVER
# ======================================================================
cv = sheet("Cover", [3, 62, 22, 18], None)
cv["B2"] = "MANCHESTER UNITED plc (NYSE: MANU)"
cv["B2"].font = Font(name=FONT, size=18, bold=True, color="1F3864")
cv["B3"] = "Equity valuation model — scenario-weighted, relegation-adjusted"
cv["B3"].font = Font(name=FONT, size=11, italic=True, color="595959")

rows = [
    ("", ""),
    ("Valuation date", "27 December 2026"),
    ("Market price (24 Dec 2026 close)", "$22.53"),
    ("Shares outstanding", "172.49m (Class A + Class B)"),
    ("Fiscal year end", "30 June"),
    ("Reporting currency", "GBP (shares quoted in USD)"),
    ("", ""),
    ("CENTRAL QUESTION", ""),
    ("", "United sit 20th in the Premier League on 11 points from 16 matches"),
    ("", "while playing Champions League football and carrying £729m of net"),
    ("", "debt. The equity has risen c.41% in 2026 on takeover speculation."),
    ("", "What is the equity worth once relegation risk is priced properly?"),
    ("", ""),
    ("CONCLUSION", ""),
    ("", "At $22.53 the market prices a 22.0% probability of relegation."),
    ("", "That is the betting market's number, not Opta's 38.5%."),
    ("", "Survive: $27.20 (+21%).  Relegated: $6.04 (-73%)."),
    ("", "Reward-to-risk is roughly 1:3.5 against the long."),
    ("", ""),
    ("WORKBOOK CONTENTS", ""),
    ("Assumptions", "All model drivers. Blue cells are inputs."),
    ("Historicals", "FY2024-FY2026 reported, Q1 FY2027 actual"),
    ("PL_Payments", "Premier League central payment ladder, calibrated"),
    ("Revenue_Build", "FY2028 segment revenue under each scenario"),
    ("Scenario_Survive", "Five-year P&L and unlevered free cash flow"),
    ("Scenario_Relegated", "Five-year P&L and unlevered free cash flow"),
    ("Valuation", "WACC, DCF, comparables, probability weighting"),
    ("Sensitivity", "Value per share across the key judgement parameters"),
    ("Simulation", "Monte Carlo output: finishing position distribution"),
    ("", ""),
    ("COLOUR CONVENTION", ""),
    ("Blue", "Hardcoded input or scenario lever — edit these"),
    ("Black", "Formula calculated on the same sheet"),
    ("Green", "Formula linking to another sheet"),
    ("", ""),
    ("SOURCES", ""),
    ("", "Manchester United plc Form 20-F FY2025 and FY2026; Q1 FY2027"),
    ("", "earnings release, 19 November 2026; Premier League central"),
    ("", "payment distribution 2025/26; UEFA 2026/27 club distribution"),
    ("", "schedule; Forbes football club valuations, 29 May 2026;"),
    ("", "Sky Sports league table, 26 December 2026."),
]
r = 5
for label, val in rows:
    if label in ("CENTRAL QUESTION", "CONCLUSION", "WORKBOOK CONTENTS",
                 "COLOUR CONVENTION", "SOURCES"):
        put(cv, f"B{r}", label, SUBHDR)
    elif label:
        put(cv, f"B{r}", label, BOLD)
        put(cv, f"C{r}", val, BLACK)
    elif val:
        put(cv, f"C{r}", val, BLACK)
    if label and label not in ("CENTRAL QUESTION", "CONCLUSION",
                               "WORKBOOK CONTENTS", "COLOUR CONVENTION", "SOURCES"):
        pass
    r += 1

# Fix two-column rows written above (label in B, description in C)
for rr in range(5, r):
    b = cv.cell(row=rr, column=2).value
    if b in ("Assumptions", "Historicals", "PL_Payments", "Revenue_Build",
             "Scenario_Survive", "Scenario_Relegated", "Valuation",
             "Sensitivity", "Simulation", "Blue", "Black", "Green"):
        cv.cell(row=rr, column=2).font = BOLD


# ======================================================================
# ASSUMPTIONS
# ======================================================================
a = sheet("Assumptions", [4, 46, 14, 14, 14, 14, 14, 44],
          "ASSUMPTIONS — all model drivers (blue = input)")

put(a, "B3", "Source / note", ITAL)
put(a, "H3", "Source", ITAL)

row = 4
section(a, row, "MARKET DATA", 8); row += 1
md = [
    ("Share price (USD)", 22.53, CUR1, "NYSE close, 24 December 2026"),
    ("Shares outstanding (m)", 172.49, NUM2, "Q1 FY2027 release, Class A + B"),
    ("GBP/USD", 1.33, NUM2, "Assumption; USD debt makes this material"),
    ("Net debt (£m, 30 Sep 2026)", 729.0, GBP1, "Gross borrowings 784.5 less cash 55.5"),
]
MKT = {}
for label, val, fmt, src in md:
    put(a, f"B{row}", label, BLACK)
    put(a, f"C{row}", val, BLUE, fmt)
    put(a, f"H{row}", src, ITAL)
    MKT[label] = f"Assumptions!$C${row}"
    row += 1
PRICE, SHARES, FX, NETDEBT = (MKT["Share price (USD)"],
                              MKT["Shares outstanding (m)"],
                              MKT["GBP/USD"],
                              MKT["Net debt (£m, 30 Sep 2026)"])
row += 1

section(a, row, "DISCOUNT RATE", 8); row += 1
dr = [
    ("Risk-free rate (10y gilt)", 0.0503, PCT2, "UK 10-year gilt, 21 December 2026"),
    ("Equity risk premium", 0.055, PCT2, "Standard mature-market assumption"),
    ("Beta", 0.65, NUM2, "Reported range 0.58-0.70"),
    ("Idiosyncratic premium", 0.020, PCT2, "Relegation and liquidity; beta understates risk"),
    ("Cost of debt", 0.085, PCT2, "Post-June 2026 refinancing into $550m notes"),
    ("Tax rate", 0.25, PCT, "UK corporation tax; cash tax near zero on losses"),
    ("Terminal growth", 0.020, PCT, "Long-run nominal growth"),
]
DR = {}
for label, val, fmt, src in dr:
    put(a, f"B{row}", label, BLACK)
    put(a, f"C{row}", val, BLUE, fmt)
    put(a, f"H{row}", src, ITAL)
    DR[label] = f"Assumptions!$C${row}"
    row += 1
RF, ERP, BETA_R, IDIO, KD, TAX, TG = (DR["Risk-free rate (10y gilt)"],
                                      DR["Equity risk premium"], DR["Beta"],
                                      DR["Idiosyncratic premium"],
                                      DR["Cost of debt"], DR["Tax rate"],
                                      DR["Terminal growth"])
row += 1

section(a, row, "PREMIER LEAGUE CENTRAL PAYMENTS", 8); row += 1
pl = [
    ("Equal share per club (£m)", 99.9, GBP1, "2025/26 distribution, all 20 clubs"),
    ("Merit payment per place (£m)", 3.76, GBP1, "UK + international, one share per place"),
    ("United facility fees (£m)", 23.7, GBP1, "Live-match fees; United are shown often"),
    ("Parachute payment, year 1 (£m)", 49.0, GBP1, "BBC Sport estimate for United"),
    ("Parachute payment, year 2 (£m)", 40.0, GBP1, "Declining schedule"),
    ("Parachute payment, year 3 (£m)", 18.0, GBP1, "Declining schedule"),
    ("EFL central distribution (£m)", 5.5, GBP1, "Championship central payment"),
]
PL = {}
for label, val, fmt, src in pl:
    put(a, f"B{row}", label, BLACK)
    put(a, f"C{row}", val, BLUE, fmt)
    put(a, f"H{row}", src, ITAL)
    PL[label] = f"Assumptions!$C${row}"
    row += 1
EQUAL, STEP, FACILITY = (PL["Equal share per club (£m)"],
                         PL["Merit payment per place (£m)"],
                         PL["United facility fees (£m)"])
PARA1, EFL = PL["Parachute payment, year 1 (£m)"], PL["EFL central distribution (£m)"]
row += 1

section(a, row, "SCENARIO PROBABILITIES AND MULTIPLES", 8); row += 1
sp = [
    ("P(relegation)", 0.237, PCT, "Monte Carlo 400k sims, w_prior = 17, corrected home advantage"),
    ("Expected finish if survive", 16, NUM, "Model expected position 15.7, rounded"),
    ("EV/Revenue multiple — survive", 7.0, MULT, "Premium PL cohort, below current 8.3x mark"),
    ("EV/Revenue multiple — relegated", 4.0, MULT, "Forbes sub-4x cohort outside the top five"),
]
SP = {}
for label, val, fmt, src in sp:
    put(a, f"B{row}", label, BLACK)
    put(a, f"C{row}", val, BLUE, fmt)
    put(a, f"H{row}", src, ITAL)
    SP[label] = f"Assumptions!$C${row}"
    row += 1
PREL, FINISH = SP["P(relegation)"], SP["Expected finish if survive"]
MULT_S, MULT_R = (SP["EV/Revenue multiple — survive"],
                  SP["EV/Revenue multiple — relegated"])
row += 1

section(a, row, "FY2028 SEGMENT ASSUMPTIONS (£m)", 8); row += 1
put(a, f"B{row}", "", BLACK)
put(a, f"C{row}", "Survive", BOLD, align="center")
put(a, f"D{row}", "Relegated", BOLD, align="center")
row += 1
seg = [
    ("Sponsorship", 168.0, 108.0, "Relegated: Adidas halved under 50% clause (-£45m)"),
    ("Retail, merchandising, licensing", 162.0, 122.0, "Volume and pricing decline"),
    ("Matchday", 135.0, 90.0, "Old Trafford fills; yields and hospitality fall"),
]
SEG = {}
for label, s_val, r_val, src in seg:
    put(a, f"B{row}", label, BLACK)
    put(a, f"C{row}", s_val, BLUE, GBP1)
    put(a, f"D{row}", r_val, BLUE, GBP1)
    put(a, f"H{row}", src, ITAL)
    SEG[label] = (f"Assumptions!$C${row}", f"Assumptions!$D${row}")
    row += 1
row += 1

section(a, row, "COST AND CASH-FLOW PATHS (£m)", 8); row += 1
put(a, f"B{row}", "Survive scenario", SUBHDR)
for i, y in enumerate(["FY2027", "FY2028", "FY2029", "FY2030", "FY2031"]):
    put(a, f"{get_column_letter(3 + i)}{row}", y, BOLD, align="center")
row += 1
SURV_ROWS = {}
surv = [
    ("Revenue", [740.0, None, 642.0, 688.0, 722.0]),
    ("Wages", [320.0, 300.0, 296.0, 305.0, 315.0]),
    ("Other operating expenses", [215.0, 215.0, 218.0, 226.0, 234.0]),
    ("Player registration amortisation", [156.0, 168.0, 172.0, 175.0, 178.0]),
    ("Squad investment (capex)", [195.0, 150.0, 165.0, 180.0, 190.0]),
]
for label, vals in surv:
    put(a, f"B{row}", label, BLACK)
    for i, v in enumerate(vals):
        col = get_column_letter(3 + i)
        if v is None:
            put(a, f"{col}{row}", "=Revenue_Build!$C$12", GREEN, GBP1)
        else:
            put(a, f"{col}{row}", v, BLUE, GBP1)
    SURV_ROWS[label] = row
    row += 1
put(a, f"H{row - 5}", "FY2027 at low end of company guidance (£740-760m)", ITAL)
put(a, f"H{row - 4}", "Q1 FY2027 wages £79.9m annualised", ITAL)
put(a, f"H{row - 2}", "Scheduled FY2027 amortisation £156m per 20-F", ITAL)
row += 1

put(a, f"B{row}", "Relegated scenario", SUBHDR)
for i, y in enumerate(["FY2027", "FY2028", "FY2029", "FY2030", "FY2031"]):
    put(a, f"{get_column_letter(3 + i)}{row}", y, BOLD, align="center")
row += 1
REL_ROWS = {}
rel = [
    ("Revenue", [740.0, None, 404.0, 548.0, 612.0]),
    ("Wages", [320.0, 232.0, 214.0, 268.0, 285.0]),
    ("Other operating expenses", [215.0, 182.0, 178.0, 205.0, 218.0]),
    ("Player registration amortisation", [156.0, 158.0, 140.0, 142.0, 150.0]),
    ("Squad investment (capex)", [195.0, 60.0, 95.0, 160.0, 175.0]),
]
for label, vals in rel:
    put(a, f"B{row}", label, BLACK)
    for i, v in enumerate(vals):
        col = get_column_letter(3 + i)
        if v is None:
            put(a, f"{col}{row}", "=Revenue_Build!$D$12", GREEN, GBP1)
        else:
            put(a, f"{col}{row}", v, BLUE, GBP1)
    REL_ROWS[label] = row
    row += 1
put(a, f"H{row - 4}", "Relegation clauses cut wages c.30%", ITAL)
put(a, f"H{row - 2}", "Amortisation continues regardless of division", ITAL)
put(a, f"H{row - 1}", "Promotion assumed at the second attempt (FY2030)", ITAL)


# ======================================================================
# HISTORICALS
# ======================================================================
h = sheet("Historicals", [4, 44, 14, 14, 14, 14, 50],
          "REPORTED FINANCIALS (£m, year to 30 June)")
put(h, "C3", "FY2024", BOLD, align="center")
put(h, "D3", "FY2025", BOLD, align="center")
put(h, "E3", "FY2026", BOLD, align="center")
put(h, "F3", "Q1 FY27", BOLD, align="center")
put(h, "G3", "Source", ITAL)

hist = [
    ("Commercial revenue", 302.9, 333.3, None, 84.1),
    ("Broadcasting revenue", 221.8, 172.9, None, 35.2),
    ("Matchday revenue", 137.1, 160.3, None, 26.8),
    ("TOTAL REVENUE", None, None, 677.6, None),
    ("", None, None, None, None),
    ("Sponsorship (within commercial)", None, 188.4, 160.5, 45.6),
    ("Retail, merchandising, licensing", None, 144.9, None, None),
    ("", None, None, None, None),
    ("Operating profit/(loss)", None, None, 22.6, -3.0),
    ("Net finance costs", None, 21.2, 69.6, 14.5),
    ("Profit/(loss) before tax", None, None, -47.0, None),
    ("Profit/(loss) for the period", None, -33.0, -43.0, -18.1),
    ("", None, None, None, None),
    ("Adjusted EBITDA", None, None, None, 27.5),
    ("Player registration amortisation", None, None, None, 46.6),
    ("Employee benefit expenses", None, None, None, 79.9),
    ("", None, None, None, None),
    ("Cash", 86.1, 86.1, 67.2, 55.5),
    ("Gross borrowings", None, 637.1, 689.0, 784.5),
    ("NET DEBT", None, None, None, None),
]
srcs = {
    "TOTAL REVENUE": "FY24/25 = sum of segments; FY26 per audited accounts",
    "Sponsorship (within commercial)": "FY2026 fell 14.8% to £160.5m",
    "Net finance costs": "FY2026 rise driven by USD debt and FX",
    "NET DEBT": "Gross borrowings less cash (company definition)",
    "Commercial revenue": "Form 20-F, FY2025",
    "Broadcasting revenue": "FY2025 fall reflects 15th place and Europa League",
    "Matchday revenue": "FY2025 rise reflects Europa League run",
    "Adjusted EBITDA": "Q1 FY2027 release, 19 November 2026",
}
row = 4
HROW = {}
for label, v24, v25, v26, vq1 in hist:
    if not label:
        row += 1
        continue
    bold = label.isupper()
    put(h, f"B{row}", label, BOLD if bold else BLACK)
    for col, v in zip("CDEF", [v24, v25, v26, vq1]):
        if v is not None:
            put(h, f"{col}{row}", v, BLUE, GBP1)
    if label in srcs:
        put(h, f"G{row}", srcs[label], ITAL)
    HROW[label] = row
    row += 1

# Live formulas where the figure is derivable
rev_row = HROW["TOTAL REVENUE"]
com, bro, mat = HROW["Commercial revenue"], HROW["Broadcasting revenue"], HROW["Matchday revenue"]
for col in "CDF":
    put(h, f"{col}{rev_row}", f"=SUM({col}{com}:{col}{mat})", BOLD, GBP1, border=TOPLINE)
put(h, f"E{rev_row}", 677.6, BLUE, GBP1, border=TOPLINE)

nd_row = HROW["NET DEBT"]
cash_row, gb_row = HROW["Cash"], HROW["Gross borrowings"]
for col in "DEF":
    put(h, f"{col}{nd_row}", f"={col}{gb_row}-{col}{cash_row}", BOLD, GBP1, border=TOPLINE)

pbt_row = HROW["Profit/(loss) before tax"]
put(h, f"E{pbt_row}",
    f"=E{HROW['Operating profit/(loss)']}-E{HROW['Net finance costs']}", BLACK, GBP1)

row += 1
put(h, f"B{row}", "FY2026 segment split is not separately disclosed in the "
                  "sources used; only sponsorship (£160.5m) is given.", ITAL)


# ======================================================================
# PL PAYMENTS
# ======================================================================
p = sheet("PL_Payments", [4, 20, 16, 16, 16, 16, 52],
          "PREMIER LEAGUE CENTRAL PAYMENT LADDER (£m, 2025/26 basis)")
put(p, "B3", "Position", BOLD, align="center")
put(p, "C3", "Equal share", BOLD, align="center")
put(p, "D3", "Facility fees", BOLD, align="center")
put(p, "E3", "Merit payment", BOLD, align="center")
put(p, "F3", "TOTAL", BOLD, align="center")
put(p, "G3", "Note", ITAL)

for i in range(20):
    rr = 4 + i
    pos = i + 1
    put(p, f"B{rr}", pos, BLACK, NUM, align="center")
    put(p, f"C{rr}", f"={EQUAL}", GREEN, GBP1)
    put(p, f"D{rr}", f"={FACILITY}", GREEN, GBP1)
    put(p, f"E{rr}", f"={STEP}*(21-B{rr})", BLACK, GBP1)
    put(p, f"F{rr}", f"=C{rr}+D{rr}+E{rr}", BOLD, GBP1)
put(p, "G4", "Merit ladder: one share per place, 20 shares for 1st, 1 for 20th", ITAL)
put(p, "G6", "United finished 3rd in 2025/26 and received £191.3m", ITAL)

row = 25
section(p, row, "CALIBRATION AGAINST PUBLISHED 2025/26 DISTRIBUTION", 7); row += 1
put(p, f"B{row}", "Club", BOLD)
put(p, f"C{row}", "Position", BOLD, align="center")
put(p, f"D{row}", "Facility", BOLD, align="center")
put(p, f"E{row}", "Model", BOLD, align="center")
put(p, f"F{row}", "Published", BOLD, align="center")
put(p, f"G{row}", "Variance", BOLD, align="center")
row += 1
for club, pos, fac, pub in [("Arsenal", 1, 23.3, 198.1),
                            ("Manchester United", 3, 23.7, 191.3),
                            ("Wolverhampton", 20, 13.5, 117.2)]:
    put(p, f"B{row}", club, BLACK)
    put(p, f"C{row}", pos, BLUE, NUM, align="center")
    put(p, f"D{row}", fac, BLUE, GBP1)
    put(p, f"E{row}", f"={EQUAL}+D{row}+{STEP}*(21-C{row})", BLACK, GBP1)
    put(p, f"F{row}", pub, BLUE, GBP1)
    put(p, f"G{row}", f"=E{row}-F{row}", BLACK, GBP1)
    row += 1
put(p, f"B{row + 1}", "Facility fees vary with live televised appearances and are "
                      "an input, not a formula.", ITAL)

row += 3
section(p, row, "RELEGATION", 7); row += 1
put(p, f"B{row}", "Parachute payment (year 1)", BLACK)
put(p, f"F{row}", f"={PARA1}", GREEN, GBP1); row += 1
put(p, f"B{row}", "EFL central distribution", BLACK)
put(p, f"F{row}", f"={EFL}", GREEN, GBP1); row += 1
put(p, f"B{row}", "Total if relegated", BOLD)
put(p, f"F{row}", f"=SUM(F{row-2}:F{row-1})", BOLD, GBP1, border=TOPLINE); row += 1
put(p, f"B{row}", "Swing from 3rd place to relegation", BOLD)
put(p, f"F{row}", f"=F6-F{row-1}", BOLD, GBP1)
put(p, f"G{row}", "Independently reported as £136.8m", ITAL)


# ======================================================================
# REVENUE BUILD
# ======================================================================
rb = sheet("Revenue_Build", [4, 44, 16, 16, 16, 52],
           "FY2028 REVENUE BRIDGE BY SCENARIO (£m)")
put(rb, "C3", "Survive", BOLD, align="center")
put(rb, "D3", "Relegated", BOLD, align="center")
put(rb, "E3", "Difference", BOLD, align="center")
put(rb, "F3", "Note", ITAL)

put(rb, "B5", "Broadcasting — PL central / parachute", BLACK)
put(rb, "C5", f"=INDEX(PL_Payments!$F$4:$F$23,{FINISH})", GREEN, GBP1)
put(rb, "D5", f"={PARA1}+{EFL}", GREEN, GBP1)
put(rb, "F5", "Survive: merit payment for the expected finishing position", ITAL)

put(rb, "B6", "Broadcasting — UEFA", BLACK)
put(rb, "C6", 0.0, BLUE, GBP1)
put(rb, "D6", 0.0, BLUE, GBP1)
put(rb, "F6", "Model P(top 7) = 0.2%: no European football in FY2028 either way", ITAL)

put(rb, "B7", "Commercial — sponsorship", BLACK)
put(rb, "C7", f"={SEG['Sponsorship'][0]}", GREEN, GBP1)
put(rb, "D7", f"={SEG['Sponsorship'][1]}", GREEN, GBP1)
put(rb, "F7", "Relegated: Adidas 50% reduction clause (c.£90m to c.£45m)", ITAL)

put(rb, "B8", "Commercial — retail, merchandising, licensing", BLACK)
put(rb, "C8", f"={SEG['Retail, merchandising, licensing'][0]}", GREEN, GBP1)
put(rb, "D8", f"={SEG['Retail, merchandising, licensing'][1]}", GREEN, GBP1)

put(rb, "B9", "Matchday", BLACK)
put(rb, "C9", f"={SEG['Matchday'][0]}", GREEN, GBP1)
put(rb, "D9", f"={SEG['Matchday'][1]}", GREEN, GBP1)
put(rb, "F9", "Old Trafford still fills; ticket yield and hospitality fall", ITAL)

for col in "CD":
    put(rb, f"{col}12", f"=SUM({col}5:{col}9)", BOLD, GBP1, border=TOPLINE)
put(rb, "B12", "TOTAL FY2028 REVENUE", BOLD)
for rr in [5, 6, 7, 8, 9, 12]:
    put(rb, f"E{rr}", f"=C{rr}-D{rr}", BLACK, GBP1)
put(rb, "E12", "=C12-D12", BOLD, GBP1, border=TOPLINE)

put(rb, "B14", "Memo: FY2026 reported revenue", BLACK)
put(rb, "C14", "=Historicals!E7", GREEN, GBP1)
put(rb, "B15", "Relegated revenue vs FY2026", BLACK)
put(rb, "D15", "=D12-C14", BLACK, GBP1)
put(rb, "F15", "Reported estimates of the relegation shortfall: £180m-£350m", ITAL)

put(rb, "B17", "Probability-weighted FY2028 revenue", BOLD)
put(rb, "C17", f"=(1-{PREL})*C12+{PREL}*D12", BOLD, GBP1)


# ======================================================================
# SCENARIO SHEETS
# ======================================================================
def scenario_sheet(name, title, rows_map, rev_source_col):
    s = sheet(name, [4, 44, 14, 14, 14, 14, 14, 46], title)
    yrs = ["FY2027", "FY2028", "FY2029", "FY2030", "FY2031"]
    for i, y in enumerate(yrs):
        put(s, f"{get_column_letter(3 + i)}3", y, BOLD, align="center")
    put(s, "H3", "Note", ITAL)

    r0 = 5
    lines = [
        ("Revenue", rows_map["Revenue"], GREEN),
        ("Wages", rows_map["Wages"], GREEN),
        ("Other operating expenses", rows_map["Other operating expenses"], GREEN),
    ]
    for label, src_row, font in lines:
        put(s, f"B{r0}", label, BLACK)
        for i in range(5):
            col = get_column_letter(3 + i)
            put(s, f"{col}{r0}", f"=Assumptions!{col}{src_row}", font, GBP1)
        r0 += 1

    ebitda_row = r0
    put(s, f"B{ebitda_row}", "ADJUSTED EBITDA", BOLD)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{ebitda_row}", f"={col}5-{col}6-{col}7", BOLD, GBP1,
            border=TOPLINE)
    put(s, f"H{ebitda_row}", "Revenue less wages less other operating expenses", ITAL)
    r0 += 2

    amort_row = r0
    put(s, f"B{amort_row}", "Player registration amortisation", BLACK)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{amort_row}",
            f"=Assumptions!{col}{rows_map['Player registration amortisation']}",
            GREEN, GBP1)
    put(s, f"H{amort_row}", "Continues regardless of division", ITAL)
    r0 += 1

    ebit_row = r0
    put(s, f"B{ebit_row}", "EBIT", BOLD)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{ebit_row}", f"={col}{ebitda_row}-{col}{amort_row}",
            BOLD, GBP1, border=TOPLINE)
    r0 += 2

    tax_row = r0
    put(s, f"B{tax_row}", "Tax on positive EBIT", BLACK)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{tax_row}", f"=MAX({col}{ebit_row},0)*{TAX}", BLACK, GBP1)
    r0 += 1

    capex_row = r0
    put(s, f"B{capex_row}", "Squad investment (capex)", BLACK)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{capex_row}",
            f"=Assumptions!{col}{rows_map['Squad investment (capex)']}", GREEN, GBP1)
    put(s, f"H{capex_row}", "Cash cost of squad investment, in place of an "
                            "amortisation add-back", ITAL)
    r0 += 1

    fcf_row = r0
    put(s, f"B{fcf_row}", "UNLEVERED FREE CASH FLOW", BOLD)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{fcf_row}",
            f"={col}{ebitda_row}-{col}{tax_row}-{col}{capex_row}", BOLD, GBP1,
            border=TOPLINE)
    put(s, f"H{fcf_row}", "EBITDA less tax less squad investment", ITAL)

    r0 += 2
    put(s, f"B{r0}", "EBITDA margin", BLACK)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{r0}", f"=IF({col}5=0,0,{col}{ebitda_row}/{col}5)", BLACK, PCT)
    r0 += 1
    put(s, f"B{r0}", "Wages / revenue", BLACK)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(s, f"{col}{r0}", f"=IF({col}5=0,0,{col}6/{col}5)", BLACK, PCT)
    put(s, f"H{r0}", "UEFA sustainability benchmark is 70% of revenue", ITAL)

    return s, fcf_row, ebitda_row


sv, SV_FCF, SV_EBITDA = scenario_sheet(
    "Scenario_Survive", "SCENARIO A — SURVIVE, NO EUROPEAN FOOTBALL (£m)",
    SURV_ROWS, "C")
rl, RL_FCF, RL_EBITDA = scenario_sheet(
    "Scenario_Relegated", "SCENARIO B — RELEGATION TO THE CHAMPIONSHIP (£m)",
    REL_ROWS, "D")


# ======================================================================
# VALUATION
# ======================================================================
v = sheet("Valuation", [4, 46, 16, 16, 16, 16, 16, 48],
          "VALUATION")

row = 3
section(v, row, "WACC", 8); row += 1
put(v, f"B{row}", "Cost of equity", BLACK)
put(v, f"C{row}", f"={RF}+{BETA_R}*{ERP}+{IDIO}", BLACK, PCT2)
put(v, f"H{row}", "Risk-free + beta x ERP + idiosyncratic premium", ITAL)
KE_CELL = f"$C${row}"; row += 1
put(v, f"B{row}", "Cost of debt", BLACK)
put(v, f"C{row}", f"={KD}", GREEN, PCT2); KD_CELL = f"$C${row}"; row += 1
put(v, f"B{row}", "Market capitalisation (£m)", BLACK)
put(v, f"C{row}", f"={PRICE}*{SHARES}/{FX}", BLACK, GBP1); MCAP_CELL = f"$C${row}"; row += 1
put(v, f"B{row}", "Net debt (£m)", BLACK)
put(v, f"C{row}", f"={NETDEBT}", GREEN, GBP1); ND_CELL = f"$C${row}"; row += 1
put(v, f"B{row}", "Equity weight", BLACK)
put(v, f"C{row}", f"={MCAP_CELL}/({MCAP_CELL}+{ND_CELL})", BLACK, PCT); WE_CELL = f"$C${row}"; row += 1
put(v, f"B{row}", "WACC", BOLD)
put(v, f"C{row}", f"={WE_CELL}*{KE_CELL}+(1-{WE_CELL})*{KD_CELL}", BOLD, PCT2,
    fill=YELLOW)
WACC_CELL = f"$C${row}"
put(v, f"H{row}", "No tax shield credited: the club is loss-making", ITAL)
row += 2

section(v, row, "DISCOUNTED CASH FLOW (cross-check, not the primary method)", 8); row += 1
put(v, f"C{row}", "FY2027", BOLD, align="center")
put(v, f"D{row}", "FY2028", BOLD, align="center")
put(v, f"E{row}", "FY2029", BOLD, align="center")
put(v, f"F{row}", "FY2030", BOLD, align="center")
put(v, f"G{row}", "FY2031", BOLD, align="center")
DCF_HDR = row; row += 1

DCF_ROWS = {}
for label, sheet_name, fcf_row in [("Survive — uFCF", "Scenario_Survive", SV_FCF),
                                   ("Relegated — uFCF", "Scenario_Relegated", RL_FCF)]:
    put(v, f"B{row}", label, BLACK)
    for i in range(5):
        col = get_column_letter(3 + i)
        put(v, f"{col}{row}", f"={sheet_name}!{col}{fcf_row}", GREEN, GBP1)
    DCF_ROWS[label] = row
    row += 1

put(v, f"B{row}", "Discount factor", BLACK)
for i in range(5):
    col = get_column_letter(3 + i)
    put(v, f"{col}{row}", f"=1/(1+{WACC_CELL})^{i + 1}", BLACK, NUM2)
DF_ROW = row; row += 2

VAL_ROWS = {}
for label, src in [("Survive", "Survive — uFCF"), ("Relegated", "Relegated — uFCF")]:
    fr = DCF_ROWS[src]
    put(v, f"B{row}", f"{label}: PV of explicit forecast", BLACK)
    put(v, f"C{row}", f"=SUMPRODUCT(C{fr}:G{fr},C{DF_ROW}:G{DF_ROW})", BLACK, GBP1)
    pv_cell = f"C{row}"; row += 1
    put(v, f"B{row}", f"{label}: terminal value", BLACK)
    put(v, f"C{row}", f"=G{fr}*(1+{TG})/({WACC_CELL}-{TG})", BLACK, GBP1)
    tv_cell = f"C{row}"; row += 1
    put(v, f"B{row}", f"{label}: PV of terminal value", BLACK)
    put(v, f"C{row}", f"={tv_cell}*G{DF_ROW}", BLACK, GBP1)
    pvtv_cell = f"C{row}"; row += 1
    put(v, f"B{row}", f"{label}: enterprise value", BOLD)
    put(v, f"C{row}", f"={pv_cell}+{pvtv_cell}", BOLD, GBP1, border=TOPLINE)
    VAL_ROWS[label] = row
    row += 2

put(v, f"B{row}", "Probability-weighted enterprise value", BOLD)
put(v, f"C{row}", f"=(1-{PREL})*C{VAL_ROWS['Survive']}+{PREL}*C{VAL_ROWS['Relegated']}",
    BOLD, GBP1)
dcf_ev = f"C{row}"; row += 1
put(v, f"B{row}", "Less net debt", BLACK)
put(v, f"C{row}", f"=-{ND_CELL}", BLACK, GBP1); row += 1
put(v, f"B{row}", "DCF equity value", BOLD)
put(v, f"C{row}", f"={dcf_ev}-{ND_CELL}", BOLD, GBP1, border=TOPLINE); dcf_eq = f"C{row}"; row += 1
put(v, f"B{row}", "DCF value per share (USD)", BOLD)
put(v, f"C{row}", f"={dcf_eq}*{FX}/{SHARES}", BOLD, CUR1)
put(v, f"H{row}", "Negative: United generate no unlevered free cash flow. "
                  "The DCF does not bind.", ITAL)
row += 2

section(v, row, "COMPARABLE COMPANIES (Forbes enterprise values, 29 May 2026)", 8); row += 1
put(v, f"B{row}", "Club", BOLD)
put(v, f"C{row}", "EV ($bn)", BOLD, align="center")
put(v, f"D{row}", "Revenue ($m)", BOLD, align="center")
put(v, f"E{row}", "EV / Revenue", BOLD, align="center")
row += 1
comps_start = row
for club, ev, rev in [("Real Madrid", 9.50, 1265), ("Barcelona", 7.60, 1060),
                      ("Manchester United", 7.20, 865), ("Liverpool", 6.20, 911),
                      ("Manchester City", 5.50, 900), ("Arsenal", 5.40, 895),
                      ("Chelsea", 4.20, 637)]:
    put(v, f"B{row}", club, BOLD if club == "Manchester United" else BLACK)
    put(v, f"C{row}", ev, BLUE, NUM2)
    put(v, f"D{row}", rev, BLUE, NUM)
    put(v, f"E{row}", f"=C{row}*1000/D{row}", BLACK, MULT)
    row += 1
comps_end = row - 1
put(v, f"B{row}", "Median", BOLD)
put(v, f"E{row}", f"=MEDIAN(E{comps_start}:E{comps_end})", BOLD, MULT, border=TOPLINE)
put(v, f"H{row}", "United carry the highest multiple in the group at 8.3x", ITAL)
row += 2

section(v, row, "PRIMARY VALUATION — SCENARIO MULTIPLES", 8); row += 1
put(v, f"B{row}", "", BOLD)
put(v, f"C{row}", "Survive", BOLD, align="center")
put(v, f"D{row}", "Relegated", BOLD, align="center")
row += 1
put(v, f"B{row}", "FY2028 revenue (£m)", BLACK)
put(v, f"C{row}", "=Revenue_Build!C12", GREEN, GBP1)
put(v, f"D{row}", "=Revenue_Build!D12", GREEN, GBP1)
rev_row_v = row; row += 1
put(v, f"B{row}", "EV / Revenue multiple", BLACK)
put(v, f"C{row}", f"={MULT_S}", GREEN, MULT)
put(v, f"D{row}", f"={MULT_R}", GREEN, MULT)
mult_row_v = row; row += 1
put(v, f"B{row}", "Enterprise value (£m)", BLACK)
for col in "CD":
    put(v, f"{col}{row}", f"={col}{rev_row_v}*{col}{mult_row_v}", BLACK, GBP1)
ev_row_v = row; row += 1
put(v, f"B{row}", "Less net debt (£m)", BLACK)
for col in "CD":
    put(v, f"{col}{row}", f"=-{ND_CELL}", BLACK, GBP1)
row += 1
put(v, f"B{row}", "Equity value (£m)", BOLD)
for col in "CD":
    put(v, f"{col}{row}", f"={col}{ev_row_v}-{ND_CELL}", BOLD, GBP1, border=TOPLINE)
eq_row_v = row; row += 1
put(v, f"B{row}", "VALUE PER SHARE (USD)", BOLD)
for col in "CD":
    put(v, f"{col}{row}", f"={col}{eq_row_v}*{FX}/{SHARES}", BOLD, CUR1, fill=YELLOW)
ps_row_v = row; row += 2

put(v, f"B{row}", "Probability of relegation", BLACK)
put(v, f"C{row}", f"={PREL}", GREEN, PCT); row += 1
put(v, f"B{row}", "PROBABILITY-WEIGHTED VALUE (USD)", BOLD)
put(v, f"C{row}", f"=(1-{PREL})*C{ps_row_v}+{PREL}*D{ps_row_v}", BOLD, CUR1,
    fill=YELLOW)
blend_cell = f"C{row}"; row += 1
put(v, f"B{row}", "Current share price (USD)", BLACK)
put(v, f"C{row}", f"={PRICE}", GREEN, CUR1); row += 1
put(v, f"B{row}", "Upside / (downside)", BOLD)
put(v, f"C{row}", f"={blend_cell}/{PRICE}-1", BOLD, PCT); row += 2

section(v, row, "WHAT THE MARKET IS PRICING", 8); row += 1
put(v, f"B{row}", "Relegation probability implied by the share price", BOLD)
put(v, f"C{row}",
    f"=(C{ps_row_v}-{PRICE})/(C{ps_row_v}-D{ps_row_v})", BOLD, PCT, fill=YELLOW)
put(v, f"H{row}", "Solve the two-state valuation for the probability that "
                  "sets fair value equal to the market price", ITAL)
row += 1
for label, prob in [("Bookmakers (4/1)", 0.200), ("Kalshi prediction market", 0.190),
                    ("Our Monte Carlo base case", 0.241), ("Opta model", 0.385),
                    ("Current form, no prior", 0.579)]:
    put(v, f"B{row}", f"Fair value at {label}", BLACK)
    put(v, f"C{row}", prob, BLUE, PCT)
    put(v, f"D{row}", f"=(1-C{row})*C{ps_row_v}+C{row}*D{ps_row_v}", BLACK, CUR1)
    put(v, f"E{row}", f"=D{row}/{PRICE}-1", BLACK, PCT)
    row += 1
row += 1
put(v, f"B{row}", "Ratcliffe precedent (Feb 2024, both share classes)", BLACK)
put(v, f"C{row}", 33.00, BLUE, CUR1)
put(v, f"H{row}", "A matching obligation on any buyer runs to February 2027", ITAL)


# ======================================================================
# SENSITIVITY
# ======================================================================
sn = sheet("Sensitivity", [4, 34, 13, 13, 13, 13, 13, 13, 13, 46],
           "SENSITIVITY — value per share (USD)")

put(sn, "B3", "Relegation probability (down) vs survive multiple (across)", SUBHDR)
mults = [5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.3]
probs = [0.00, 0.10, 0.19, 0.241, 0.30, 0.385, 0.50, 0.579]

put(sn, "B5", "P(relegation)", BOLD)
for j, m in enumerate(mults):
    put(sn, f"{get_column_letter(3 + j)}5", m, BOLD, MULT, align="center")
for i, pr in enumerate(probs):
    rr = 6 + i
    put(sn, f"B{rr}", pr, BLUE, PCT)
    for j in range(len(mults)):
        col = get_column_letter(3 + j)
        put(sn, f"{col}{rr}",
            f"=((1-$B{rr})*(Revenue_Build!$C$12*{col}$5-{NETDEBT})"
            f"+$B{rr}*(Revenue_Build!$D$12*{MULT_R}-{NETDEBT}))*{FX}/{SHARES}",
            BLACK, CUR1, border=BOX)
put(sn, "J6", "Base case is 24.1% relegation at a 7.0x survive multiple", ITAL)
put(sn, "J7", "Relegated multiple held at 4.0x throughout", ITAL)

put(sn, "B16", "Relegation probability (down) vs relegated multiple (across)", SUBHDR)
rmults = [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]
put(sn, "B18", "P(relegation)", BOLD)
for j, m in enumerate(rmults):
    put(sn, f"{get_column_letter(3 + j)}18", m, BOLD, MULT, align="center")
for i, pr in enumerate(probs):
    rr = 19 + i
    put(sn, f"B{rr}", pr, BLUE, PCT)
    for j in range(len(rmults)):
        col = get_column_letter(3 + j)
        put(sn, f"{col}{rr}",
            f"=((1-$B{rr})*(Revenue_Build!$C$12*{MULT_S}-{NETDEBT})"
            f"+$B{rr}*(Revenue_Build!$D$12*{col}$18-{NETDEBT}))*{FX}/{SHARES}",
            BLACK, CUR1, border=BOX)

put(sn, "B29", "Break-even analysis", SUBHDR)
put(sn, "B31", "Relegation probability that justifies the current price", BLACK)
put(sn, "C31", f"=(C34-{PRICE})/(C34-C33)", BLACK, PCT, fill=YELLOW)
put(sn, "B33", "Value if relegation is certain", BLACK)
put(sn, "C33", f"=(Revenue_Build!$D$12*{MULT_R}-{NETDEBT})*{FX}/{SHARES}", BLACK, CUR1)
put(sn, "B34", "Value if survival is certain", BLACK)
put(sn, "C34", f"=(Revenue_Build!$C$12*{MULT_S}-{NETDEBT})*{FX}/{SHARES}", BLACK, CUR1)
put(sn, "B35", "Spread between the two states", BOLD)
put(sn, "C35", "=C34-C33", BOLD, CUR1, border=TOPLINE)
put(sn, "B36", "Upside if survive", BLACK)
put(sn, "C36", f"=C34/{PRICE}-1", BLACK, PCT)
put(sn, "B37", "Downside if relegated", BLACK)
put(sn, "C37", f"=C33/{PRICE}-1", BLACK, PCT)
put(sn, "B38", "Reward-to-risk ratio", BOLD)
put(sn, "C38", "=ABS(C36/C37)", BOLD, MULT)
put(sn, "J38", "Below 1.0x means the downside outweighs the upside", ITAL)


# ======================================================================
# SIMULATION
# ======================================================================
sm = sheet("Simulation", [4, 26, 16, 16, 20, 16, 48],
           "MONTE CARLO OUTPUT — 100,000 simulated seasons")

pos_df = pd.read_csv(f"{DATA}/position_distribution.csv")
curve_df = pd.read_csv(f"{DATA}/prior_weight_curve.csv")
rel_df = pd.read_csv(f"{DATA}/league_relegation_probs.csv")

put(sm, "B3", "Manchester United finishing position distribution", SUBHDR)
put(sm, "B4", "Position", BOLD, align="center")
put(sm, "C4", "Probability", BOLD, align="center")
put(sm, "D4", "Cumulative", BOLD, align="center")
for i, r_ in pos_df.iterrows():
    rr = 5 + i
    put(sm, f"B{rr}", int(r_["position"]), BLACK, NUM, align="center")
    put(sm, f"C{rr}", float(r_["probability"]), BLUE, PCT)
    put(sm, f"D{rr}", f"=SUM($C$5:C{rr})", BLACK, PCT)
put(sm, "B26", "P(relegation) = positions 18-20", BOLD)
put(sm, "C26", "=SUM(C22:C24)", BOLD, PCT, fill=YELLOW)
put(sm, "F5", "Base case: prior weight = 17 pseudo-matches", ITAL)
put(sm, "F6", "Expected points 39.3; expected position 15.7", ITAL)

put(sm, "B29", "Relegation probability vs weight on last season's form", SUBHDR)
put(sm, "B30", "Prior weight", BOLD, align="center")
put(sm, "C30", "P(relegation)", BOLD, align="center")
put(sm, "D30", "Expected points", BOLD, align="center")
put(sm, "E30", "Expected position", BOLD, align="center")
for i, r_ in curve_df.iterrows():
    rr = 31 + i
    put(sm, f"B{rr}", float(r_["w_prior"]), BLACK, NUM, align="center")
    put(sm, f"C{rr}", float(r_["p_relegated"]), BLUE, PCT)
    put(sm, f"D{rr}", float(r_["mean_points"]), BLUE, NUM2)
    put(sm, f"E{rr}", float(r_["mean_position"]), BLUE, NUM2)
put(sm, "G31", "w_prior = 0: take the current table at face value", ITAL)
put(sm, "G32", "w_prior ~ 6 reproduces Opta's 38.5%", ITAL)
put(sm, "G33", "w_prior ~ 20 reproduces the bookmakers' 20%", ITAL)

start = 31 + len(curve_df) + 2
put(sm, f"B{start}", "Relegation probability, all clubs", SUBHDR)
put(sm, f"B{start + 1}", "Club", BOLD)
put(sm, f"C{start + 1}", "Points", BOLD, align="center")
put(sm, f"D{start + 1}", "P(relegation)", BOLD, align="center")
put(sm, f"E{start + 1}", "Expected points", BOLD, align="center")
for i, r_ in rel_df.head(10).iterrows():
    rr = start + 2 + list(rel_df.head(10).index).index(i)
    put(sm, f"B{rr}", str(r_["team"]),
        BOLD if r_["team"] == "Manchester United" else BLACK)
    put(sm, f"C{rr}", int(r_["points"]), BLUE, NUM, align="center")
    put(sm, f"D{rr}", float(r_["p_relegated"]), BLUE, PCT)
    put(sm, f"E{rr}", float(r_["exp_points"]), BLUE, NUM2)



# ======================================================================
# SURVIVAL ANALYSIS
# ======================================================================
sv2 = sheet("Survival_Analysis", [4, 34, 15, 15, 15, 15, 54],
            "SURVIVAL ANALYSIS — the base rate against the table")

put(sv2, "B3", "The historical base rate", SUBHDR)
put(sv2, "B5", "PL seasons completed", BLACK); put(sv2, "D5", 34, BLUE, NUM)
put(sv2, "B6", "Bottom at Christmas, survived", BLACK); put(sv2, "D6", 4, BLUE, NUM)
put(sv2, "B7", "Bottom at Christmas, relegated", BLACK)
put(sv2, "D7", "=D5-D6", BLACK, NUM)
put(sv2, "B8", "Base rate of relegation", BOLD)
put(sv2, "D8", "=D7/D5", BOLD, PCT, fill=YELLOW)
put(sv2, "G5", "The base rate is unconditional: it pools clubs cut adrift "
               "with clubs two points from safety", ITAL)

put(sv2, "B10", "The four clubs that survived", SUBHDR)
put(sv2, "B11", "Club", BOLD); put(sv2, "C11", "Season", BOLD, align="center")
put(sv2, "D11", "Pts at Xmas", BOLD, align="center")
put(sv2, "E11", "Final pts", BOLD, align="center")
put(sv2, "F11", "Final pos", BOLD, align="center")
surv_df = pd.read_csv(f"{DATA}/xmas_survivors.csv")
r = 12
for _, x in surv_df.iterrows():
    put(sv2, f"B{r}", str(x["club"]), BLACK)
    put(sv2, f"C{r}", str(x["season"]), BLACK, align="center")
    put(sv2, f"D{r}", int(x["pts_at_xmas"]), BLUE, NUM, align="center")
    put(sv2, f"E{r}", int(x["final_pts"]), BLUE, NUM, align="center")
    put(sv2, f"F{r}", int(x["final_pos"]), BLUE, NUM, align="center")
    r += 1
put(sv2, f"B{r}", "Manchester United 2026/27", BOLD)
put(sv2, f"C{r}", "2026/27", BOLD, align="center")
put(sv2, f"D{r}", 11, BLUE, NUM, align="center")
put(sv2, f"E{r}", 39.3, BLUE, NUM2, align="center")
put(sv2, f"F{r}", 15.7, BLUE, NUM2, align="center")
put(sv2, f"G{r}", "Projected. Every survivor had exactly 10 points; "
                  "United have 11.", ITAL)

r += 2
put(sv2, f"B{r}", "Compression at the bottom", SUBHDR); r += 1
put(sv2, f"B{r}", "Position", BOLD, align="center")
put(sv2, f"C{r}", "Club", BOLD)
put(sv2, f"D{r}", "Points", BOLD, align="center")
put(sv2, f"E{r}", "Gap to United", BOLD, align="center")
r += 1
first_tbl = r
for pos, club, pts in [(13, "Everton", 19), (14, "Nottingham Forest", 18),
                       (15, "Coventry City", 16), (16, "Sunderland", 15),
                       (17, "Fulham", 13), (18, "Ipswich Town", 13),
                       (19, "Crystal Palace", 12), (20, "Manchester United", 11)]:
    put(sv2, f"B{r}", pos, BLACK, NUM, align="center")
    put(sv2, f"C{r}", club, BOLD if pos == 20 else BLACK)
    put(sv2, f"D{r}", pts, BLUE, NUM, align="center")
    put(sv2, f"E{r}", f"=D{r}-$D${first_tbl + 7}", BLACK, NUM, align="center")
    r += 1
put(sv2, f"B{r + 1}", "Gap from bottom to safety (17th)", BOLD)
put(sv2, f"D{r + 1}", f"=D{first_tbl + 4}-D{first_tbl + 7}", BOLD, NUM,
    align="center", fill=YELLOW)
put(sv2, f"G{r + 1}", "One win closes the gap entirely", ITAL)


# ======================================================================
# PERFORMANCE
# ======================================================================
pf = sheet("Performance", [4, 36, 14, 14, 14, 14, 56],
           "UNDERLYING PERFORMANCE — separating luck from structure")

put(pf, "B3", "Shot profile", SUBHDR)
prof = [
    ("Shots taken", 296, "1st of 20", "Most in the league"),
    ("Shots per game", 18.5, "1st of 20", ""),
    ("Shots faced", 192, "9th of 20", ""),
    ("xG per shot (United)", 0.11, "19th of 20", "Chance quality created"),
    ("xG per shot (opponents)", 0.16, "20th of 20", "Chance quality conceded — worst"),
    ("Opponent shots inside box", 0.746, "1st of 20", "Highest share in the league"),
    ("Opponent shots blocked", 0.220, "19th of 20", "Second fewest"),
    ("Clean sheets", 0, "19th (joint)", "None in 18 matches"),
    ("Expected points shortfall", -16.1, "Worst", "Largest in the division"),
]
r = 4
for label, val, rank, note in prof:
    put(pf, f"B{r}", label, BLACK)
    put(pf, f"C{r}", val, BLUE, PCT if isinstance(val, float) and val < 1 and val > 0.5 else NUM2)
    put(pf, f"D{r}", rank, BLACK, align="center")
    put(pf, f"G{r}", note, ITAL)
    r += 1

r += 1
put(pf, f"B{r}", "Reconciliation: shots x quality = xG", SUBHDR); r += 1
put(pf, f"B{r}", "United: shots", BLACK); put(pf, f"C{r}", 296, BLUE, NUM)
us = r; r += 1
put(pf, f"B{r}", "United: xG per shot", BLACK); put(pf, f"C{r}", 0.11, BLUE, NUM2)
uq = r; r += 1
put(pf, f"B{r}", "United: implied xG", BOLD)
put(pf, f"C{r}", f"=C{us}*C{uq}", BOLD, NUM2, border=TOPLINE); r += 1
put(pf, f"B{r}", "United: goals scored", BLACK); put(pf, f"C{r}", 21, BLUE, NUM)
ug = r; r += 1
put(pf, f"B{r}", "Finishing gap", BOLD)
put(pf, f"C{r}", f"=C{ug}-C{r-2}", BOLD, NUM2)
put(pf, f"G{r}", "Negative: genuine underperformance, will partly regress", ITAL)
r += 2
put(pf, f"B{r}", "Opponents: shots", BLACK); put(pf, f"C{r}", 192, BLUE, NUM)
os_ = r; r += 1
put(pf, f"B{r}", "Opponents: xG per shot", BLACK); put(pf, f"C{r}", 0.16, BLUE, NUM2)
oq = r; r += 1
put(pf, f"B{r}", "Implied xGA", BOLD)
put(pf, f"C{r}", f"=C{os_}*C{oq}", BOLD, NUM2, border=TOPLINE)
put(pf, f"G{r}", "The underlying contest is close to level: a mid-table team", ITAL)
r += 2
put(pf, f"B{r}", "xG estimates by provider", SUBHDR); r += 1
xg_df = pd.read_csv(f"{DATA}/xg_sources.csv")
put(pf, f"B{r}", "Source", BOLD); put(pf, f"C{r}", "xG", BOLD, align="center")
put(pf, f"D{r}", "xGA", BOLD, align="center"); r += 1
for _, x in xg_df.iterrows():
    put(pf, f"B{r}", str(x["source"]), BLACK)
    put(pf, f"C{r}", float(x["xg"]), BLUE, NUM2)
    if pd.notna(x["xga"]):
        put(pf, f"D{r}", float(x["xga"]), BLUE, NUM2)
    r += 1
put(pf, f"G{r - 4}", "Providers model chances differently; we carry the range", ITAL)


# ======================================================================
# TAKEOVER
# ======================================================================
tk = sheet("Takeover", [4, 36, 16, 16, 16, 16, 54],
           "TAKEOVER OPTION — reported figures, valued as an option")

put(tk, "B3", "Reported scenarios (press reporting, not company disclosure)", SUBHDR)
put(tk, "B4", "Scenario", BOLD)
put(tk, "C4", "EV (£m)", BOLD, align="center")
put(tk, "D4", "Per share", BOLD, align="center")
put(tk, "E4", "Premium", BOLD, align="center")
tk_df = pd.read_csv(f"{DATA}/takeover_values.csv")
r = 5
for _, x in tk_df.iterrows():
    put(tk, f"B{r}", str(x["case"]), BLACK)
    put(tk, f"C{r}", float(x["enterprise_value_gbp_m"]), BLUE, GBP1)
    put(tk, f"D{r}", f"=(C{r}-{NETDEBT})*{FX}/{SHARES}", BLACK, CUR1)
    put(tk, f"E{r}", f"=D{r}/{PRICE}-1", BLACK, PCT)
    put(tk, f"G{r}", str(x["note"]), ITAL)
    r += 1

r += 1
put(tk, f"B{r}", "Option-adjusted value", SUBHDR); r += 1
put(tk, f"B{r}", "Fundamental value (survive)", BLACK)
put(tk, f"C{r}", f"=Valuation!C{ps_row_v}", GREEN, CUR1)
fs = r; r += 1
put(tk, f"B{r}", "Fundamental value (relegated)", BLACK)
put(tk, f"C{r}", f"=Valuation!D{ps_row_v}", GREEN, CUR1)
fr = r; r += 1
put(tk, f"B{r}", "P(relegation)", BLACK)
put(tk, f"C{r}", f"={PREL}", GREEN, PCT)
pr = r; r += 1
put(tk, f"B{r}", "P(takeover | survival)", BLACK)
put(tk, f"C{r}", 0.15, BLUE, PCT)
pt = r; r += 1
put(tk, f"B{r}", "Takeover price", BLACK)
put(tk, f"C{r}", 33.00, BLUE, CUR1)
tp = r; r += 1
put(tk, f"B{r}", "Value, survival branch", BLACK)
put(tk, f"C{r}", f"=C{pt}*C{tp}+(1-C{pt})*C{fs}", BLACK, CUR1)
vb = r; r += 1
put(tk, f"B{r}", "OPTION-ADJUSTED VALUE", BOLD)
put(tk, f"C{r}", f"=(1-C{pr})*C{vb}+C{pr}*C{fr}", BOLD, CUR1, fill=YELLOW)
oav = r; r += 1
put(tk, f"B{r}", "Versus market", BOLD)
put(tk, f"C{r}", f"=C{oav}/{PRICE}-1", BOLD, PCT); r += 1
put(tk, f"B{r}", "Takeover probability implied by the price", BOLD)
put(tk, f"C{r}", f"=(({PRICE}-C{pr}*C{fr})/(1-C{pr})-C{fs})/(C{tp}-C{fs})",
    BOLD, PCT, fill=YELLOW)
put(tk, f"G{r}", "What the market is paying for the bid talk", ITAL)

r += 2
put(tk, f"B{r}", "Sensitivity: value per share", SUBHDR); r += 1
put(tk, f"B{r}", "P(takeover)", BOLD)
prices = [33.00, 41.88, 45.27, 53.75]
for j, pxx in enumerate(prices):
    put(tk, f"{get_column_letter(3 + j)}{r}", pxx, BOLD, CUR1, align="center")
hdr_r = r; r += 1
for pt_v in [0.0, 0.10, 0.15, 0.20, 0.30, 0.40]:
    put(tk, f"B{r}", pt_v, BLUE, PCT)
    for j in range(len(prices)):
        col = get_column_letter(3 + j)
        put(tk, f"{col}{r}",
            f"=(1-$C${pr})*($B{r}*{col}${hdr_r}+(1-$B{r})*$C${fs})"
            f"+$C${pr}*$C${fr}", BLACK, CUR1, border=BOX)
    r += 1
put(tk, f"G{hdr_r + 1}", "Takeover probability applied only within the survival "
                         "branch: a Championship club is a different asset", ITAL)



# ======================================================================
# VALIDATION
# ======================================================================
vd = sheet("Validation", [4, 34, 14, 14, 14, 14, 56],
           "MODEL VALIDATION — out-of-sample test and goodness of fit")

put(vd, "B3", "Out-of-sample test", SUBHDR)
put(vd, "B4", "Predictor: 2025/26 goal rates only. Target: 2026/27 points "
              "to date. No current-season data enters the prediction.", ITAL)
rb = pd.read_csv(f"{DATA}/out_of_sample_robustness.csv")
put(vd, "B6", "Subset", BOLD)
put(vd, "C6", "Clubs", BOLD, align="center")
put(vd, "D6", "Correlation", BOLD, align="center")
put(vd, "E6", "R-squared", BOLD, align="center")
put(vd, "F6", "Implied w", BOLD, align="center")
r = 7
for _, x in rb.iterrows():
    hi = "Excluding Manchester United" in str(x["subset"])
    put(vd, f"B{r}", str(x["subset"]), BOLD if hi else BLACK)
    put(vd, f"C{r}", int(x["n"]), BLUE, NUM, align="center")
    put(vd, f"D{r}", float(x["correlation"]), BLUE, NUM2, align="center")
    put(vd, f"E{r}", float(x["r_squared"]), BLUE, NUM2, align="center")
    put(vd, f"F{r}", float(x["implied_prior_weight"]), BLUE, NUM2,
        align="center", fill=YELLOW if hi else None)
    r += 1
put(vd, "G7", "United alone drag the league-wide correlation from 0.73 to 0.59", ITAL)
put(vd, "G9", "Excluding the subject is the correct calibration choice: you "
              "cannot use United's own residual to set the weight applied to "
              "United", ITAL)

r += 1
put(vd, f"B{r}", "Base case used", BOLD)
put(vd, f"F{r}", 17.0, BLUE, NUM2, align="center")
put(vd, f"G{r}", "Independently implied by the test at 18.5 — the judgement "
                 "is validated, not assumed", ITAL)
r += 2

put(vd, f"B{r}", "Goodness of fit (in-sample)", SUBHDR); r += 1
put(vd, f"B{r}", "Measure", BOLD)
put(vd, f"C{r}", "Model", BOLD, align="center")
put(vd, f"D{r}", "Observed", BOLD, align="center")
put(vd, f"E{r}", "Error", BOLD, align="center")
r += 1
gof = pd.read_csv(f"{DATA}/goodness_of_fit.csv")
for _, x in gof.iterrows():
    put(vd, f"B{r}", str(x["measure"]), BLACK)
    put(vd, f"C{r}", float(x["model"]), BLUE, NUM2, align="center")
    put(vd, f"D{r}", float(x["observed"]), BLUE, NUM2, align="center")
    put(vd, f"E{r}", f"=C{r}-D{r}", BLACK, NUM2, align="center")
    r += 1
put(vd, f"G{r - 4}", "Home advantage applied symmetrically (sqrt either side) "
                     "so it redistributes goals rather than creating them", ITAL)

r += 1
put(vd, f"B{r}", "Largest out-of-sample misses", SUBHDR); r += 1
put(vd, f"B{r}", "Club", BOLD)
put(vd, f"C{r}", "Predicted", BOLD, align="center")
put(vd, f"D{r}", "Actual", BOLD, align="center")
put(vd, f"E{r}", "Residual", BOLD, align="center")
put(vd, f"F{r}", "Points", BOLD, align="center")
r += 1
oos = pd.read_csv(f"{DATA}/out_of_sample_test.csv")
for _, x in pd.concat([oos.head(4), oos.tail(3)]).iterrows():
    hi = x["team"] == "Manchester United"
    put(vd, f"B{r}", str(x["team"]), BOLD if hi else BLACK)
    put(vd, f"C{r}", float(x["pred_ppm"]), BLUE, NUM2, align="center")
    put(vd, f"D{r}", float(x["actual_ppm"]), BLUE, NUM2, align="center")
    put(vd, f"E{r}", f"=D{r}-C{r}", BLACK, NUM2, align="center")
    put(vd, f"F{r}", float(x["residual_pts_16"]), BLUE, NUM2, align="center")
    r += 1


# ======================================================================
# LEVERAGE
# ======================================================================
lv = sheet("Leverage", [4, 36, 16, 16, 16, 16, 54],
           "FIXTURE LEVERAGE — what a single result is worth")

mp = pd.read_csv(f"{DATA}/match_prediction.csv").iloc[0]
put(lv, "B3", "Dated prediction, recorded before kick-off", SUBHDR)
put(lv, "B5", "Fixture", BLACK); put(lv, "D5", str(mp["fixture"]), BLUE)
put(lv, "B6", "Kick-off", BLACK); put(lv, "D6", str(mp["kickoff"]), BLUE)
put(lv, "B7", "Expected goals, United", BLACK)
put(lv, "D7", float(mp["lambda_home"]), BLUE, NUM2)
put(lv, "B8", "Expected goals, Forest", BLACK)
put(lv, "D8", float(mp["lambda_away"]), BLUE, NUM2)
put(lv, "B9", "United win", BOLD)
put(lv, "D9", float(mp["p_home_win"]), BLUE, PCT, fill=YELLOW)
put(lv, "B10", "Draw", BLACK); put(lv, "D10", float(mp["p_draw"]), BLUE, PCT)
put(lv, "B11", "Forest win", BLACK)
put(lv, "D11", float(mp["p_away_win"]), BLUE, PCT)
put(lv, "B12", "Sum (control)", BLACK)
put(lv, "D12", "=SUM(D9:D11)", BLACK, PCT, border=TOPLINE)
put(lv, "G9", "A model that cannot be wrong is not a model. This one is "
              "dated and falsifiable.", ITAL)

put(lv, "B14", "What the result is worth", SUBHDR)
put(lv, "B15", "Result", BOLD)
put(lv, "C15", "P(relegation)", BOLD, align="center")
put(lv, "D15", "Change vs base", BOLD, align="center")
put(lv, "E15", "Expected final points", BOLD, align="center")
lev = pd.read_csv(f"{DATA}/fixture_leverage.csv")
r = 16
for _, x in lev.iterrows():
    put(lv, f"B{r}", str(x["result"]).title(), BLACK)
    put(lv, f"C{r}", float(x["p_relegated"]), BLUE, PCT, align="center")
    put(lv, f"D{r}", f"=C{r}-{PREL}", BLACK, PCT, align="center")
    put(lv, f"E{r}", float(x["exp_points"]), BLUE, NUM2, align="center")
    r += 1
put(lv, f"B{r}", "Swing, win versus defeat", BOLD)
put(lv, f"C{r}", f"=C{r-1}-C{r-3}", BOLD, PCT, align="center", fill=YELLOW)
put(lv, f"G{r}", "One match in December moves survival by 21 points of "
                 "probability", ITAL)

r += 2
put(lv, f"B{r}", "Survival curve — points from the next six matches", SUBHDR); r += 1
put(lv, f"B{r}", "Points taken", BOLD, align="center")
put(lv, f"C{r}", "P(relegation)", BOLD, align="center")
put(lv, f"D{r}", "Expected final points", BOLD, align="center")
r += 1
sc = pd.read_csv(f"{DATA}/survival_curve.csv")
for _, x in sc.iterrows():
    put(lv, f"B{r}", int(x["points_from_next_6"]), BLUE, NUM, align="center")
    put(lv, f"C{r}", float(x["p_relegated"]), BLUE, PCT, align="center")
    put(lv, f"D{r}", float(x["exp_final_points"]), BLUE, NUM2, align="center")
    r += 1
put(lv, f"G{r - 6}", "Two wins and two draws from six (8 points) cuts "
                     "relegation risk to about 14%", ITAL)

del wb["Sheet"]
wb.save(OUT)
print(f"Written: {OUT}")
