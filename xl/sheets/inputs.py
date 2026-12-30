"""Inputs sheet: every input with its full provenance (DATA-01, D-06, D-10, D-11)."""
from dataclasses import dataclass
from typing import Tuple

from config.schema import SECTIONS, Kind, Status
from xl.layout import (
    LABEL_COL, TIMELINE_FIRST_COL, TIMELINE_LAST_COL, col_for_year, col_letter,
    setup_sheet,
)
from xl.selector import direct_ets_state, selector_state
from xl.sheets.common import (
    get_or_add,
    num_role_for_unit, write_legend_row, write_synthetic_banner,
    write_title_band,
)
from xl.styles import SheetKind

INPUT_COLUMNS = ("ID", "Description", "Value as published", "Published unit",
                 "Conversion factor", "Model value", "Model unit",
                 "Price basis", "Source ID", "Status", "Rationale / notes")
HEADER_ROW = 10
FIRST_RECORD_ROW = 11
LAST_COL = TIMELINE_LAST_COL  # AQ for 2026-2055


@dataclass(frozen=True)
class InputsLayout:
    header_row: int
    record_rows: Tuple[Tuple[str, int], ...]
    series_model_rows: Tuple[Tuple[str, int], ...]
    series_year_rows: Tuple[Tuple[str, int], ...]  # required (IN-08)


def _assign_rows(dataset):
    """First pass: section band rows and record rows (zero-based)."""
    bands = []
    rows = {}
    row = FIRST_RECORD_ROW
    for section in SECTIONS:
        recs = [r for r in dataset.inputs if r.section == section]
        if not recs:
            continue
        bands.append((section, row))
        row += 1
        for r in recs:
            rows[r.id] = row
            row += 3 if r.kind is Kind.SERIES else 1
    return bands, rows


def _notes(r):
    text = r.rationale + (" | Ref: " + r.note if r.note else "")
    return text if text.strip() else "–"


def _selector_band(ws, styles, cells, state=("Market-based", "Central"),
                   toggle="Off"):
    """Model selectors (D-26, OUT-04): Sel_Scenario at G8, Sel_Basis at G9, Sel_DirectETS at G10."""
    sec = styles.get("section")
    cells.text(ws, 6, LABEL_COL,
               "Model selectors (choose here; every Measures, MACC, "
               "Exposure and Sensitivity result follows)", sec)
    for c in range(LABEL_COL + 1, LAST_COL + 1):
        cells.blank(ws, 6, c, sec)
    rows = (
        (7, "Sel_Scenario", "Carbon price scenario (Low = NGFS Current "
         "Policies, Central = NDCs, High = Net Zero 2050)", state[1],
         "=List_Scenario", "Select scenario",
         "Default Central; drives the carbon value and MACC reference line"),
        (8, "Sel_Basis", "Emissions basis for Scope 2 electricity "
         "(GHG Protocol Scope 2 Guidance)", state[0], "=List_Basis",
         "Select basis", "Default Market-based. Both bases have to be "
         "reported; the Dashboard shows the other one beside it"),
        (9, "Sel_DirectETS", "Direct EU ETS1 on stationary fuels (default "
         "Off: average fuel load about 3 MW is far below the 20 MW rated "
         "thermal input threshold of Directive 2003/87/EC Annex I; see the "
         "Baseline thermal-load row)", toggle, "=List_OnOff",
         "Select Off/On", "Default Off. On = stationary fuels pay the ETS1 "
         "price instead of ETS2 (never both)"),
    )
    for r, name, desc, value, source, title, note in rows:
        cells.text(ws, r, 1, name, styles.get("label"))
        cells.text(ws, r, 2, desc, styles.get("text"))
        cells.text(ws, r, 6, value, styles.get("selector"))
        cells.text(ws, r, 7, note, styles.get("text"))
        cells.validation(ws, r, 6, r, 6, {
            "validate": "list", "source": source,
            "input_title": title,
            "input_message": "Choose a value from the list.",
            "error_title": "Invalid entry",
            "error_message": "Pick one of the listed values.",
            "error_type": "stop",
        })
        cells.define_name(name, "=Inputs!$G$%d" % (r + 1))


def build_inputs(wb, styles, cells, dataset, cfg):
    ws = get_or_add(wb, "Inputs")
    setup_sheet(ws, SheetKind.INPUTS, freeze_row=FIRST_RECORD_ROW, freeze_col=3,
                header_last_row=HEADER_ROW)
    write_title_band(
        cells, styles, ws, "Inputs",
        "Every model input with its published value, unit, conversion, "
        "price basis, source and status",
        "Model value = Value as published x Conversion factor. Units on "
        "every row. Sign convention: outflows negative, abatement positive.",
        LAST_COL)
    if dataset.synthetic:
        write_synthetic_banner(cells, styles, ws, 3, LAST_COL)
    write_legend_row(cells, styles, ws, 4)
    _selector_band(ws, styles, cells, selector_state(dataset),
                   direct_ets_state(dataset))

    hdr = styles.get("header")
    for i, name in enumerate(INPUT_COLUMNS):
        cells.text(ws, HEADER_ROW, LABEL_COL + i, name, hdr)
    yr = styles.get("header_year", "year")
    c0 = TIMELINE_FIRST_COL
    cells.formula(ws, HEADER_ROW, c0, "=Time_FirstYear", yr,
                  value=cfg.timeline_start)
    for k in range(1, len(cfg.timeline_years)):
        prev = col_letter(c0 + k - 1)
        cells.formula(ws, HEADER_ROW, c0 + k,
                      "=%s%d+1" % (prev, HEADER_ROW + 1), yr,
                      value=cfg.timeline_start + k)

    bands, rows = _assign_rows(dataset)
    const_values = dict((r.id, r.published_value) for r in dataset.inputs
                        if r.section == "Constants" and r.kind is Kind.SCALAR)
    sec = styles.get("section")
    for name, row in bands:
        cells.text(ws, row, LABEL_COL, name, sec)
        for c in range(LABEL_COL + 1, LAST_COL + 1):
            cells.blank(ws, row, c, sec)

    record_rows = []
    series_rows = []
    year_rows = []
    for r in dataset.inputs:
        row = rows[r.id]
        R = row + 1
        record_rows.append((r.id, row))
        series = r.kind is Kind.SERIES
        cells.text(ws, row, 1, r.id, styles.get("label"))
        cells.text(ws, row, 2, r.description, styles.get("text"))
        cells.text(ws, row, 4, r.published_unit, styles.get("unit"))
        pub_num = num_role_for_unit(r.published_unit)
        if series:
            cells.text(ws, row, 3, "Series in timeline ->", styles.get("text"))
        else:
            cells.number(ws, row, 3, r.published_value,
                         styles.get("input", pub_num))
        if r.section == "Constants":
            factor = 1.0
            cells.text(ws, row, 5, "– (base constant)", styles.get("text"))
        else:
            cr = rows[r.conversion_ref] + 1
            factor = const_values[r.conversion_ref]
            cells.formula(ws, row, 5, "=G%d" % cr,
                          styles.get("calc", "factor"), value=factor)
        model_num = num_role_for_unit(r.model_unit)
        if series:
            cells.text(ws, row, 6, "See next row", styles.get("text"))
        elif r.section == "Constants":
            cells.formula(ws, row, 6, "=D%d" % R,
                          styles.get("calc", model_num),
                          value=r.published_value)
        else:
            cells.formula(ws, row, 6, "=D%d*F%d" % (R, R),
                          styles.get("calc", model_num),
                          value=r.published_value * factor)
        cells.text(ws, row, 7, r.model_unit, styles.get("unit"))
        cells.text(ws, row, 8, r.price_basis.label, styles.get("text"))
        cells.text(ws, row, 9, r.source_id or "–", styles.get("text"))
        status_role = ("status_assumption" if r.status is Status.ASSUMPTION
                       else "status_sourced")
        cells.text(ws, row, 10, r.status.label, styles.get(status_role))
        cells.text(ws, row, 11, _notes(r), styles.get("text"))
        if not series:
            cells.define_name(r.id, "=Inputs!$G$%d" % R)
            continue
        for y, v in r.series:
            cells.number(ws, row, col_for_year(y), v,
                         styles.get("input", pub_num))
        mrow = row + 1
        series_rows.append((r.id, mrow))
        cells.text(ws, mrow, 1, "  model value", styles.get("label"))
        cells.text(ws, mrow, 2, "Model value = published x conversion factor",
                   styles.get("text"))
        cells.text(ws, mrow, 7, r.model_unit, styles.get("unit"))
        for y, v in r.series:
            col = col_for_year(y)
            cells.formula(ws, mrow, col,
                          "=%s%d*$F$%d" % (col_letter(col), R, R),
                          styles.get("calc", model_num), value=v * factor)
        yrow = row + 2
        year_rows.append((r.id, yrow))
        cells.text(ws, yrow, 1, "  point year (fixed)", styles.get("label"))
        cells.text(ws, yrow, 2, "Series point years as published (source "
                   "metadata, not an input; locked). Independent of First "
                   "model year", styles.get("text"))
        for y, v in r.series:
            # WR-02: a locked constant, not the unlocked input style; the
            # Carbon anchor check also compares it with the published year
            cells.number(ws, yrow, col_for_year(y), y,
                         styles.get("calc", "year"))
    return InputsLayout(HEADER_ROW, tuple(record_rows), tuple(series_rows),
                        tuple(year_rows))
