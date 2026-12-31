"""Notes shell: scope, conventions, limitations, exclusions.

Prose carries no figures that are also input values; it refers to input ids.
The list of transcribed inputs is generated from the dataset.
"""
from config.build_config import EXCEL_RECORD, VERSION_LOG
from config.schema import Status
from xl.layout import LABEL_COL, setup_sheet
from xl.sheets.carbon import (
    EUA_NOTE, NGFS_ATTRIBUTION, NGFS_LICENCE, NGFS_MODIFIED,
    ngfs_model_text)
from xl.sheets.common import get_or_add, disclaimer_text, write_title_band
from xl.styles import SheetKind

LAST_COL = 8
WRAP = 130
ABOUT = (
    "Every number on the Inputs sheet is either sourced to a cited real-world "
    "dataset or labelled as an analyst assumption with its rationale.",
)
CONVENTIONS = (
    "Money basis: real terms, EUR 2025. Inputs priced in another year "
    "are restated on the Rates sheet by a visible euro-area HICP ratio; "
    "Eurostat SBS values used only in ratios, the 2026-S1 context prices and "
    "exchange rates are exempt, and the PBL values stated in EUR 2026 are used "
    "as stated because no annual 2026 HICP exists yet (price year is a label, "
    "not verified).",
    "Energy basis: MWh on a net calorific value (NCV) basis to match Eurostat "
    "balances; gas prices and DESNZ factors are converted from gross "
    "calorific value.",
    "Reference year: the common year Base_RefYear for SBS, the energy balance "
    "and air accounts.",
    "Scope of prices: energy prices exclude VAT and other recoverable taxes "
    "(Eurostat X_VAT); the model is pre-tax.",
)
LIMITATIONS = (
    "The Belgian C20 + C21 average is dominated by large petrochemical and "
    "pharmaceutical sites, so a medium household-products firm's derived "
    "energy intensity is probably overstated; no unsourced size adjustment is "
    "applied.",
    "Naphtha is kept as a flagged line: it is sector-specific and not "
    "addressable by the six decarbonisation measures.",
    "The energy balance sector covers NACE divisions C20 and C21, so the value-added "
    "scaling base is C20 + C21.",
    "The 2024 air emissions accounts were imputed by Eurostat in the October "
    "2026 edition used here. Eurostat has since published revised values "
    "(docs/DATA_LOG.md). They feed a cross-check only.",
    "The UK DESNZ heat factor is used as a Belgian proxy.",
    "Both Scope 2 factors are those of 2024, the year of the energy data, "
    "and are held flat after that. No official Belgian projection of the "
    "grid factor is used, and AIB publishes no projection of the residual "
    "mix. The residual mix moves a lot from year to year (see the note on "
    "EF_ResidualMB), and the market-based results move with it.",
    "The RVO cost price year is assumed to be the list year.",
    "The DEA indirect-investment difference (heat pump minus boiler) is "
    "excluded from capex and shown as a memo line on the Measures "
    "sheet.",
    "No size or illiquidity premium is added to the discount rate; the "
    "MACC rank-stability block on the Sensitivity sheet re-ranks the "
    "measures at several real hurdle rates instead.",
    "Discount rate: the euro cost of capital of specialty chemical firms in "
    "Europe (Damodaran, January 2026), deflated with the expected inflation "
    "that the source itself uses (Fin_InflationLongRun). It is an after-tax "
    "cost of capital, while the cash flows are before tax. That mixture "
    "favours measures with a positive net present value.",
    "The NGFS carbon prices are those of the model's own EU 28 region, "
    "which still includes the United Kingdom.",
    "Alternative conversion route: a US-CPI route would give a factor "
    "(input Carbon_NGFS_AltRouteFactor) instead of the Eurostat route factor, so carbon prices "
    "about a quarter higher (computed from Eurostat data, see "
    "docs/DATA_LOG.md); tested as the NGFS currency conversion "
    "route driver of the tornado on the Sensitivity sheet.",
)
LEGAL_SOURCES = ("Src_ETSDirective", "Src_Reg2026_667", "Src_Dec2026_2402",
                 "Src_Reg1099")


def legal_status_note(inputs):
    """Notes paragraph on legal parameters, generated from the config
    statuses so it cannot drift from the Inputs Status column."""
    legal = [r for r in inputs if r.source_id in LEGAL_SOURCES]
    if not legal:
        return "No legal parameters in this dataset."
    sourced = [r for r in legal if r.status is Status.SOURCED]
    assumed = [r for r in legal if r.status is Status.ASSUMPTION]
    parts = []
    if sourced:
        parts.append("Legal parameters read in the texts in force: %s."
                     % ", ".join(r.id for r in sourced))
    if assumed:
        parts.append("Analyst assumptions, because the legal text was not "
                     "read: %s." % ", ".join(r.id for r in assumed))
    parts.append("The quotes are in docs/DATA_LOG.md, section Legal texts.")
    return " ".join(parts)


MEASURES_TITLE = "Measures and MACC method"
MEASURES_METHOD = (
    "Cash flows are pre-tax, ex-VAT and in real EUR 2025. Year 0 is 2026 "
    "(undiscounted), operating flows run 2027-2055 and are discounted at "
    "year end.",
    "The heat pump and the fleet measure use incremental capex over the "
    "boiler or diesel van the firm would buy anyway. LED, VSD and PV use full cost. The full-capex NPV memo "
    "line is for transparency only.",
    "Assets are replaced like-for-like at the same real capex, with no "
    "learning-curve decline. Life left in 2055 is credited as a "
    "straight-line residual value.",
    "The financial NPV includes any subsidy (Meas_*_Subsidy, default 0) and "
    "drives IRR, payback and abatement cost. NPV before subsidy is shown "
    "alongside it.",
    "Electricity valuation (an analyst assumption): every electricity change "
    "is valued at the full Eurostat X_VAT band price (BL_ElecPrice), which "
    "includes network charges and levies. PV output is treated as fully "
    "self-consumed (a check keeps it below the remaining load) with no "
    "export value, so the PV saving is an upper bound: self-consumed solar "
    "avoids the energy part of the bill but only part of the network "
    "charges and levies. The fleet's charging electricity is costed at the "
    "same full price, so its saving is fuel avoided less charging at that "
    "price.",
    "Gas basis of the electricity factors: the market-based residual mix "
    "(EF_ResidualMB, AIB) is CO2 only, while the location-based grid factor "
    "(EF_GridLB, EEA) and the fuel factors are CO2e. Market-based "
    "electricity tonnes therefore exclude non-CO2 gases, so the two bases "
    "and the MACC rankings under them are not on an identical gas basis; "
    "the gap is not quantified in the model.",
    "Carbon value at the selected NGFS scenario is a shadow-price lens, not "
    "cash. Cash carbon costs by channel are on the Exposure sheet.",
    "The electricity stack applies efficiency, electrification and solar "
    "first, then the renewable contract on the residual. Measures interact "
    "and the stack fixes one order, so per-measure results are not fully "
    "independent (an independence limitation). The market-based electricity "
    "tonnes of the six measures sum exactly to the baseline market-based "
    "electricity emissions; only the split between measures depends on the "
    "stack order. Under the location-based basis the contract "
    "abates nothing.",
    "The MACC is a cost-ranked screening, not an optimiser. It ignores "
    "interactions beyond the stack and non-financial costs (see Kesicki and "
    "Ekins below). A negative cost does not mean that a measure is easy: "
    "staff time, downtime and tight budgets are outside the model.",
    "Ranking: the measures are ranked by levelised abatement cost only. Net "
    "present value and IRR stand beside the rank and do not set it. The "
    "renewable electricity contract is a purchase without upfront outlay, "
    "so it has no IRR.",
    "Heat pump IRR: the heat pump costs more to run than the boiler in every "
    "year, so its IRR comes only from the residual value credited at the "
    "end. It shows a loss, not a return.",
    "NPV incl. carbon value of a single measure uses the full NGFS price for "
    "electricity too, although the power price of the base year already "
    "contains a carbon cost. The two overlap, so that line is an upper "
    "value. The cash costs on the Exposure sheet subtract the part already "
    "in the price.",
    "Chart technique: the MACC is an area chart on a date axis whose "
    "positions are cumulative tCO2e, so bar widths equal annual abatement. "
    "The axis is set to Date axis (time scale) in the file; a build step "
    "does this because the charting library always writes automatic.",
    "MACC eligibility (one rule for the flag and the bar width): a measure "
    "is shown on the MACC only if both its present value of abated tonnes "
    "(the cost denominator) and its average annual abated tonnes (the bar "
    "width) on the selected basis are above zero (M_*_Eligible). Otherwise "
    "it stays in the ranked table as n/a, ranks last and has zero width, so "
    "no bar can have a negative width whatever the inputs.",
    "Key assumptions behind the measure results. Chosen by the analyst: "
    "Meas_LED_Coverage, Meas_PV_Size and all Meas_Fleet_* inputs. Proxies "
    "from another country or sector: Meas_LED_LightingShare (US chemical "
    "industry), Meas_LED_SavingRate and Meas_VSD_MotorShare (EU industry as "
    "a whole). Sourced but favourable or old: Meas_RC_GOPrice (a producer-"
    "side value), Meas_HP_FullLoadHours (a subsidy reference case) and the "
    "JRC heat split (2009).",
    "The annuity-method reconciliation is an internal check, not a client "
    "output: equivalent annual cost divided by equivalent annual tonnes, "
    "both annualised with one capital recovery factor over the operating "
    "years, recomputed from the yearly rows. It equals the levelised cost "
    "before subsidy for any profile; the tolerances Const_AnnuityTolAbs "
    "and Const_AnnuityTolRel only absorb floating-point rounding, so a "
    "small error in one yearly cash-flow cell already fails the check.",
)

EXPOSURE_TITLE = "Carbon exposure and sensitivity method"
EXPOSURE_METHOD = (
    "Cash carbon price paths are market-anchored: the observed 2025 EUA "
    "average (Carbon_EUA_Avg2025) is the starting point, converges linearly "
    "to the selected NGFS scenario path by the convergence years "
    "(Carbon_ETS1_ConvYear, Carbon_ETS2_ConvYear), and follows NGFS "
    "afterwards.",
    "ETS2 cost = ETS2-scope tonnes x ETS2 price. It is zero before "
    "Carbon_ETS2_StartYear. Fuel suppliers are the regulated parties and "
    "are assumed to pass 100% of the cost on to the firm (an analyst "
    "assumption).",
    "Electricity pass-through = purchased MWh x MEF x PTR x (ETS1 price - "
    "embedded 2025 EUA). Subtracting the EUA already embedded in the 2025 "
    "power price makes it a change versus what the baseline already paid, "
    "so it can be negative under the Low scenario.",
    "The renewable electricity contract does not reduce cash carbon cost: "
    "the power price is set by the marginal plant whichever certificates "
    "the firm buys. It affects only the market-based emissions inventory "
    "and the internal carbon price lens.",
    "The direct ETS1 toggle (Sel_DirectETS) moves stationary fuel from "
    "ETS2 to ETS1. The two exclude each other in law (Annex III of Directive "
    "2003/87/EC leaves out fuels used in EU ETS activities) and in the model "
    "(both price rows come from one On/Off switch); a check confirms that "
    "the price rows never overlap. Automated tests, not the in-sheet check, exercise "
    "the Off and On branches.",
    "The internal carbon price is a non-cash decision lens on Scope 1 + 2 "
    "of the selected basis. It is never added to a cash total.",
    "Discounting uses 2026 as year 0 over the exposure window "
    "(Expo_LastYear), the same discount factors as the Measures sheet.",
    "The sensitivity metric is the carbon-inclusive portfolio NPV: "
    "financial NPV plus the discounted avoided cash carbon cost.",
    "Sensitivity grids are closed-form formulas built from gross carbon "
    "present values, so there are no Data Tables and they work in Excel "
    "for the web.",
    "The tornado ranks one-at-a-time swings of the main drivers; rank "
    "stability re-ranks the measures at several hurdle rates.",
)
EXPOSURE_LIMITATIONS = (
    "The emission factor for carbon in power prices (Pass_MEF) is the "
    "official Commission factor for Belgium, the average CO2 intensity of "
    "fossil-fuel power. It assumes that fossil plants set the power price, "
    "and it is held flat after 2030. PTR 1.0 is the upper end of the "
    "literature (Fabra and Reguant 2014; Sijm et al. 2006); the range 0.6 "
    "to 1.0 is tested. Both choices make the electricity part of the "
    "carbon cost an upper bound. Commission staff expect that a marginal "
    "factor would lower the compensation of carbon costs in power prices by "
    "58% over 2030-2040, because plants without fossil fuel set the price "
    "more often (SWD(2026) 616, Part 4).",
    "Industrial retail tariffs are assumed to pass the wholesale carbon "
    "change through one-for-one on top of a flat real tariff, a "
    "simplification.",
    "ETS2 prices CO2 while the DESNZ factors are CO2e, and the diesel "
    "factor includes an average biofuel blend; the effect is under 1%.",
    "The DEA efficiency figures are assumed to be on a lower heating value "
    "(LHV) basis.",
    "Carbon costs that a heat supplier passes on are not modelled, which "
    "understates the exposure slightly.",
    "Central reaches the NGFS price by 2030, a steep rise from 2028 that is "
    "far above official EU price assumptions (see Price cross-check); change "
    "the convergence years to test.",
    "ETS2 prices are not lowered for the extra allowances that the law "
    "releases once the price passes the threshold (Carbon_ETS2_StabPrice, "
    "until 2029). Central passes it in 2029. No price floor is modelled.",
    "Free-allocation benchmarks are not modelled (a share input, default "
    "0).",
    "The CBAM screen is as of 2026-12-30.",
)


METHOD_CHOICES = (
    "Representative firm: the baseline is built from official Eurostat "
    "sector statistics for Belgian NACE C20 and scaled to one mid-sized "
    "firm using the Base_* inputs. It is not a real company, so company-"
    "specific data can replace the Base_* inputs without changing any "
    "formula.",
    "NGFS anchoring: the cash carbon price starts at the observed EUA "
    "average (Carbon_EUA_Avg2025) and converges linearly to the NGFS path "
    "by the convergence-year inputs (Carbon_ETS1_ConvYear, "
    "Carbon_ETS2_ConvYear). Low, Central and High map to Current Policies, "
    "NDCs and Net Zero 2050. Anchoring keeps the early years consistent "
    "with the market while the scenarios still differ in the long run.",
    "Levelised abatement cost: the cost of a measure is the present value "
    "of its net cost divided by the present value of its abated tonnes, so "
    "measures with different lives and cash profiles are comparable on one "
    "number. The annuity form (equivalent annual cost / equivalent annual "
    "tonnes, Const_AnnuityTolRel) is an internal check of the same figure, "
    "recomputed from the yearly rows.",
    "Pass-through netting: the electricity carbon cost reaches the firm "
    "through the power price at the pass-through rate Pass_PTR and is "
    "netted against the embedded EUA already in the baseline price. The "
    "renewable electricity contract therefore changes the emissions "
    "inventory but saves no cash carbon cost.",
    "Closed-form sensitivities: net present value is linear in the price "
    "deltas, so each grid cell is a plain formula on gross carbon present "
    "values. No Data Tables are used, the grid centre equals the base "
    "case, and the grids work in Excel for the web.",
    "Location-based and market-based treatment: both bases are calculated "
    "from the same activity data and a selector picks one. The two are "
    "never added. Under the location-based basis the renewable contract "
    "abates nothing, because the grid factor does not change when "
    "certificates are bought.",
)
LIMITATIONS_P5 = (
    "Marginal abatement cost curves are criticised in Kesicki, F. and "
    "Ekins, P. (2012), Climate Policy 12(2), 219-236, "
    "doi:10.1080/14693062.2011.582347. The critiques that apply here are: "
    "the curve has no interactions between measures beyond the stack "
    "order; it is static, with no intertemporal dynamics; it ignores "
    "non-financial barriers and ancillary benefits; and uncertainty is not "
    "shown in the bar widths, while the assumptions behind a bar can be "
    "opaque.",
    "Scope: all cash flows are pre-tax and ex-VAT. Corporate tax, "
    "depreciation allowances and subsidies other than the Meas_*_Subsidy "
    "inputs are not modelled.",
    "Independence: apart from the electricity stack order, measures are "
    "treated as independent of each other. Real projects interact "
    "through shared loads, shared roofs and shared budgets, which this "
    "model does not capture.",
    "The firm is a representative firm built from sector statistics, not a "
    "real company, so results show the method and the order of magnitude, "
    "not a prediction for any single site.",
    "NGFS carbon prices are model shadow prices, not market forecasts. "
    "They show what a scenario needs to reach its emissions path, not what "
    "the EU ETS will clear at.",
    "Some sensitivities are not tested in the sheet: the lifetime and "
    "heat-share cases are note-only values calculated in Python at build "
    "and are not live cells.",
)
WORDING_TITLE = "Dashboard wording"
DASHBOARD_WORDING = (
    "The tile with the carbon cost without the measures and the "
    "exposure-by-scenario chart use Expo_CumBAU_Sel and the Expo_Cum* series, which are cumulative and "
    "undiscounted; the discounted figure (Expo_DiscBAU_Sel) is shown as a "
    "sub-line.")


def _eur(x):
    return "%s EUR %s" % ("minus" if x < 0 else "plus",
                          format(abs(round(x)), ","))


def python_verified_note(inputs):
    """One paragraph of note-only sensitivities, computed in Python at
    build time (text, not formulas)."""
    from checkmodel.baseline_reference import model_values
    from checkmodel.sensitivity_reference import untested_note_values
    o = untested_note_values(inputs)
    v = model_values(inputs)
    lp, hs = v["Sens_Note_LifePct"] * 100, v["Sens_Note_HPShareDelta"] * 100
    return (
        "Python-verified at build for the default inputs, not a live cell "
        "and not updated when inputs change: portfolio NPV incl. carbon "
        "changes by %s / %s when LED lifetime moves by minus %g%% / plus %g%%, by "
        "%s / %s when VSD lifetime moves by minus %g%% / plus %g%%, and by %s / %s "
        "when the low-temperature heat share moves by minus %g / plus %g percentage "
        "points." % (
            _eur(o["led_life_low"]), _eur(o["led_life_high"]), lp, lp,
            _eur(o["vsd_life_low"]), _eur(o["vsd_life_high"]), lp, lp,
            _eur(o["hp_share_low"]), _eur(o["hp_share_high"]), hs, hs))


CROSS_TITLE = "Price cross-check"


def price_cross_check_paras(inputs):
    """Carbon cost with other published prices, computed in Python at
    build time (text, not formulas)."""
    from checkmodel.exposure_reference import (compute_exposure,
                                               price_cross_check)
    c = compute_exposure(inputs, "Market-based", "Central",
                         "Off").scen["NDC"].cum
    x = {k: (bau, av) for k, bau, av in price_cross_check(inputs)}

    def e(v):
        return "EUR %s" % format(round(v), ",")
    g, m, o = x["GCAM"], x["MESSAGEix-GLOBIOM"], x["official"]
    return (
        "Central is one NGFS scenario (Nationally Determined Contributions, "
        "NDCs) in one model (REMIND-MAgPIE). It is not a forecast: an NGFS "
        "price is what a model needs to reach an emissions path. The carbon "
        "cost depends heavily on that choice.",
        "Computed at build for the default inputs, not a live cell: over the "
        "exposure window, undiscounted and with Direct EU ETS off, the carbon "
        "cost without the measures is %s on the Central path. The same NGFS scenario "
        "gives %s in the model GCAM and %s in MESSAGEix-GLOBIOM. Official EU "
        "price assumptions give %s. The measures avoid %s, %s, %s and %s of "
        "these amounts." % (e(c["total_bau"]), e(g[0]), e(m[0]), e(o[0]),
                            e(c["avoided"]), e(g[1]), e(m[1]), e(o[1])),
        "Official assumptions: for EU ETS the ECB staff projections of "
        "December 2026 up to 2029, deflated with the inflation of the same "
        "projections, then the values that Commission staff used for 2030 "
        "and 2035 (SWD(2026) 616). For ETS2 the ECB staff values for 2028 "
        "and 2029, then the same level, because no official value for later "
        "years was found. The inputs are the Cross_ rows on Inputs.",
        energy_part_para(inputs),
    )


def energy_part_para(inputs):
    """What the electricity savings are worth without network charges and
    levies, computed in Python at build time (text, not formulas)."""
    from checkmodel.measures_reference import compute_measures, energy_part_case
    case, npv, order = energy_part_case(inputs)
    full = compute_measures(inputs, "Market-based", "Central")
    names = {"PV": "rooftop solar", "VSD": "variable-speed drives",
             "LED": "LED lighting"}
    parts = ["%s EUR %s (%s EUR/tCO2e)" % (
        names[k], format(round(case[k][0]), ","), format(round(case[k][1]), ","))
        for k in ("PV", "VSD", "LED")]
    rank = {k: i for i, k in enumerate(order, 1)}
    return (
        "Value of saved electricity: the model uses the full average tariff "
        "with network charges and levies. If only the energy and supply part "
        "could be saved (Cross_PE_EnergyPart), the net present values would "
        "be %s, %s and %s. LED lighting would move from rank %d to rank %d, "
        "and the portfolio would be worth EUR %s before carbon instead of "
        "EUR %s. The true value lies between the two cases. Market-based, "
        "computed at build for the default inputs, not a live cell." % (
            parts[0], parts[1], parts[2],
            full.ranks[[m.key for m in full.measures].index("LED")],
            rank["LED"], format(round(npv), ","),
            format(round(sum(m.npv for m in full.measures)), ",")))


EXCLUSIONS = (
    "Scope 3 is excluded: no official sector-level Scope 3 intensity for "
    "Belgian chemicals was found and no synthetic figure is used.",
    "Process emissions are excluded from Scope 1.",
    "Non-energy (feedstock) use is excluded from energy.",
)


class _N(object):
    def __init__(self, ws, cells, styles):
        self.ws, self.cells, self.styles, self.r = ws, cells, styles, 4

    def section(self, title):
        self.r += 2
        sec = self.styles.get("section")
        self.cells.text(self.ws, self.r, LABEL_COL, title, sec)
        for c in range(LABEL_COL + 1, LAST_COL + 1):
            self.cells.blank(self.ws, self.r, c, sec)

    def para(self, text):
        words, cur, lines = text.split(), "", []
        for w in words:
            if cur and len(cur) + 1 + len(w) > WRAP:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w) if cur else w
        if cur:
            lines.append(cur)
        for ln in lines:
            self.r += 1
            self.cells.text(self.ws, self.r, LABEL_COL, ln,
                            self.styles.get("label"))


def carbon_notes(sources):
    return (
        "NGFS carbon prices are model shadow prices (marginal abatement "
        "costs), not market prices.",
        "Scenario mapping: Low = Current Policies, Central = Nationally "
        "Determined Contributions (NDCs), High = Net Zero 2050.",
        "Pinned model and region: " + ngfs_model_text(sources) + ".",
        "Conversion route: US$2010 divided by the 2010 average US "
        "dollars per euro (Eurostat), then multiplied by euro-area HICP 2025 "
        "over 2010. Limitation: it assumes the US dollar kept its 2010 real "
        "value against the euro; a US-CPI route would give the factor in input Carbon_NGFS_AltRouteFactor, so "
        "prices about 25% higher (computed from Eurostat data, see "
        "docs/DATA_LOG.md), tested as the NGFS currency "
        "conversion route driver of the tornado on the Sensitivity sheet.",
        "EUA anchor: " + EUA_NOTE + ".",
        NGFS_ATTRIBUTION, NGFS_MODIFIED, NGFS_LICENCE,
    )


def build_notes(wb, styles, cells, dataset, cfg):
    ws = get_or_add(wb, "Notes")
    setup_sheet(ws, SheetKind.NOTES, freeze_row=4, freeze_col=1)
    write_title_band(
        cells, styles, ws, "Notes",
        "Method choices, limitations, corrections, version log and Excel "
        "verification record", "Prose refers to input ids rather than repeating "
        "figures", LAST_COL)
    n = _N(ws, cells, styles)
    cells.text(ws, 4, LABEL_COL, disclaimer_text(dataset.sources),
               styles.get("label"))
    n.section("About this model")
    for t in ABOUT:
        n.para(t)
    n.section("Data scope and conventions")
    for t in CONVENTIONS:
        n.para(t)
    n.section("Limitations")
    for t in LIMITATIONS:
        n.para(t)
    n.para(legal_status_note(dataset.inputs))
    n.section("Exclusions")
    for t in EXCLUSIONS:
        n.para(t)
    n.section("Carbon price notes")
    if not dataset.synthetic:
        for t in carbon_notes(dataset.sources):
            n.para(t)
    n.section("Transcribed inputs")
    n.para("Typed in from a web page and checked against it:")
    for r in dataset.inputs:
        if (r.note.startswith("Transcribed")
                or r.rationale.startswith(("Transcribed",
                                           "Unverified transcription"))):
            n.para("%s: %s" % (r.id, r.description))
    if not dataset.synthetic:
        n.section(MEASURES_TITLE)
        for t in MEASURES_METHOD:
            n.para(t)
        n.section(EXPOSURE_TITLE)
        for t in EXPOSURE_METHOD:
            n.para(t)
        n.section("Limitations: carbon exposure")
        for t in EXPOSURE_LIMITATIONS:
            n.para(t)
        n.para(python_verified_note(dataset.inputs))
        n.section(CROSS_TITLE)
        for t in price_cross_check_paras(dataset.inputs):
            n.para(t)
        n.section("Method choices")
        for t in METHOD_CHOICES:
            n.para(t)
        n.section("Limitations: method and scope")
        for t in LIMITATIONS_P5:
            n.para(t)
        n.section(WORDING_TITLE)
        n.para(DASHBOARD_WORDING)
    n.section("Version log")
    n.r += 1
    for c, h in zip((LABEL_COL, LABEL_COL + 1, LABEL_COL + 2),
                    ("Version", "Date", "Change")):
        cells.text(ws, n.r, c, h, styles.get("header"))
    for v, d, ch in VERSION_LOG:
        n.r += 1
        for c, t in zip((LABEL_COL, LABEL_COL + 1, LABEL_COL + 2), (v, d, ch)):
            cells.text(ws, n.r, c, t, styles.get("label"))
    n.section("Excel verification record")
    for t in EXCEL_RECORD:
        n.para(t)
    return None
