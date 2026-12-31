"""Carbon prices section inputs: the 2025 allowance price, the legal
parameters of ETS2 and EU ETS, and the NGFS price points.

The legal values were read in the texts published by the Publications Office
of the EU. The quotes, addresses and hashes are in docs/DATA_LOG.md, section
"Legal texts".
"""
import datetime
from typing import Tuple

from config._helpers import NA, Status, scalar, series
from config.schema import PriceBasis, Source

_D = datetime.date(2026, 12, 29)
_SEC = "Carbon prices"
_S = Status.SOURCED

SOURCES = (
    Source("Src_COM2026_596", "European Commission",
           "Report on the functioning of the European carbon market in 2025, "
           "COM(2026) 596 final, section 3.2, Auction price",
           "https://climate.ec.europa.eu/document/download/"
           "55aa1fb6-55a5-4ba7-b375-77ab6423980c_en"
           "?filename=com_2026_596_en.pdf",
           "9 November 2026", datetime.date(2026, 12, 31),
           "European Commission document; reuse allowed under Decision "
           "2011/833/EU, source acknowledged"),
    Source("Src_ETSDirective", "European Parliament and Council",
           "Directive 2003/87/EC (EU ETS), consolidated text: Annex I, "
           "Chapter IVa (ETS2) and Annex III",
           "https://data.europa.eu/eli/dir/2003/87/2024-03-01",
           "consolidated text of 1 March 2024, the latest one when read", _D,
           "EU legal text; reuse with source acknowledged"),
    Source("Src_Reg2026_667", "European Parliament and Council",
           "Regulation (EU) 2026/667 of 11 March 2026 amending the European "
           "Climate Law, Article 2: ETS2 postponed until 2028",
           "https://data.europa.eu/eli/reg/2026/667/oj",
           "OJ L, 2026/667, 18.3.2026", _D,
           "EU legal text; reuse with source acknowledged"),
    Source("Src_Dec2026_2402", "European Parliament and Council",
           "Decision (EU) 2026/2402 of 21 October 2026 amending Decision "
           "(EU) 2015/1814 as regards the market stability reserve for "
           "buildings, road transport and additional sectors",
           "https://data.europa.eu/eli/dec/2026/2402/oj",
           "OJ L, 2026/2402, 28.10.2026", _D,
           "EU legal text; reuse with source acknowledged"),
    Source("Src_NGFSPhaseV",
           "Network for Greening the Financial System (NGFS); data hosted by "
           "IIASA",
           "NGFS long-term climate scenarios Phase V (v5.0), variable "
           "Price|Carbon, model REMIND-MAgPIE 3.3-4.8, region EU 28",
           "https://data.ene.iiasa.ac.at/ngfs/",
           "Phase V, November 2024; run version 2 of 2026-03-17 in the IIASA "
           "scenario database, read with guest access (request and sha256 in "
           "docs/DATA_LOG.md)", datetime.date(2026, 12, 29),
           "Adapted CC BY 4.0 (NGFS Phase 5 Scenario Explorer licence): "
           "parts and adapted material may "
           "be shared with attribution (\"NGFS Phase 5 Scenario Explorer, "
           "hosted by IIASA\", (c) NGFS Phase 5 Scenario Explorer), a "
           "statement that values were modified, and no implied endorsement"),
    Source("Src_ECBProj", "European Central Bank",
           "Eurosystem staff macroeconomic projections for the euro area, "
           "December 2026: technical assumptions on allowance prices, and "
           "HICP inflation",
           "https://www.ecb.europa.eu/press/projections/html/"
           "ecb.projections202612_eurosystemstaff~871a29237f.en.html",
           "December 2026", _D,
           "ECB website information: free use if it is accurate and the ECB "
           "is cited; changes must be stated (prices are deflated here); "
           "buyers of a document that is sold must be told that the "
           "information is free on the ECB website"),
    Source("Src_SWD2026_616", "European Commission",
           "Commission Staff Working Document SWD(2026) 616 final, impact "
           "assessment for the revision of the EU ETS, Parts 3 and 4",
           "https://climate.ec.europa.eu/document/download/"
           "42652813-1d08-4a09-8194-80a35592e816_en"
           "?filename=swd_2026_616_part_4_en.pdf",
           "17 July 2026", _D,
           "European Commission document; reuse with source acknowledged"),
)  # type: Tuple[Source, ...]

def _legal(id_, desc, val, unit, art, rationale, src="Src_ETSDirective",
           basis=NA):
    """Parameter taken from a legal text; docs/DATA_LOG.md has the quote."""
    return scalar(id_, _SEC, desc, val, unit, "Const_None", unit, basis,
                  src, _S, rationale,
                  "Text read 2026-12-29: %s; quote in docs/DATA_LOG.md, "
                  "Legal texts" % art)


_FUEL = ("ETS2 covers fuels released for consumption and burned in "
         "manufacturing (IPCC category 1A2) and road transport (1A3b). It "
         "leaves out fuels used in the activities of Annex I, so a site is "
         "either under EU ETS or under ETS2. The fuel supplier surrenders "
         "the allowances and passes the cost on in the fuel price")
_NOT_FUEL = ("Not a fuel released for consumption. The producer pays under "
             "EU ETS or ETS2. The cost passed on in power prices is modelled "
             "on the Exposure sheet; the cost passed on in the price of "
             "purchased heat is not, which understates the exposure slightly")


def _scope(id_, desc, flag):
    return _legal(id_, desc, flag, "flag (1/0)",
                  "Directive 2003/87/EC, Annex III",
                  _FUEL if flag else _NOT_FUEL)


INPUTS = (
    scalar("Carbon_EUA_Avg2025", _SEC,
           "Observed EU ETS1 allowance price, average of the auctions in "
           "2025",
           73.43, "EUR/tCO2", "Const_None", "EUR/tCO2",
           PriceBasis("EUR", 2025, "nominal"), "Src_COM2026_596",
           _S,
           "Stated in the Commission's report on the carbon market in 2025. "
           "It is the start of the cash price paths and the carbon price "
           "taken as already contained in the 2025 power price",
           "Report, Auction price: \"The average price in 2025 was EUR "
           "73.43\". Lowest auction price of the year 59.76, highest 84.60"),
    _legal("Carbon_ETS2_StartYear",
           "First year of ETS2 (after the postponement)", 2028, "year",
           "Regulation (EU) 2026/667, Article 2",
           "Auctions and the duty to surrender allowances start in 2028. A "
           "further delay is tested in the tornado (Sens_ETS2_StartDelay)",
           src="Src_Reg2026_667"),
    _legal("Carbon_ETS2_StartYearEnacted",
           "ETS2 start year before the postponement (memo)", 2027, "year",
           "Directive 2003/87/EC, Article 30d(1)",
           "Memo only, replaced by Carbon_ETS2_StartYear"),
    _legal("Carbon_ETS2_StabPrice",
           "ETS2 price above which extra allowances are released, EUR per "
           "allowance (2020 prices)",
           45, "EUR/tCO2e", "Directive 2003/87/EC, Article 30h(2)",
           "Indexed with the European consumer price index for 2020, so it "
           "is restated to EUR 2025 on the Rates sheet. It triggers a "
           "release; it is not a price cap. Applies until 31 December 2029",
           basis=PriceBasis("EUR", 2020, "real")),
    _legal("Carbon_ETS2_StabMonths",
           "Consecutive months above that price before the release", 2,
           "months", "Directive 2003/87/EC, Article 30h(2)",
           "Trigger condition of the release"),
    _legal("Carbon_ETS2_StabRelease",
           "Allowances released when the price condition is met",
           20, "allowances (million)", "Directive 2003/87/EC, Article 30h(2)",
           "Context only: the model does not lower the price path for a "
           "release"),
    _legal("Carbon_ETS2_StabReleaseExtra",
           "Further allowances added to that release since October 2026",
           20, "allowances (million)",
           "Decision (EU) 2015/1814, Article 1a(7), as amended by Decision "
           "(EU) 2026/2402",
           "Context only: doubles the release of Article 30h(2)",
           src="Src_Dec2026_2402"),
    _legal("Carbon_ETS2_TripleTrigger",
           "Price multiple of the preceding six-month average that triggers "
           "the larger release", 3, "multiple",
           "Directive 2003/87/EC, Article 30h(3)",
           "Context only, not used in a calculation"),
    _legal("Carbon_ETS2_TripleRelease",
           "Allowances released at that price multiple", 150,
           "allowances (million)", "Directive 2003/87/EC, Article 30h(3)",
           "Context only, not used in a calculation"),
    _scope("Carbon_ETS2_Scope_Gas", "Natural gas covered by ETS2 (1) or not (0)", 1),
    _scope("Carbon_ETS2_Scope_LPG", "LPG covered by ETS2 (1) or not (0)", 1),
    _scope("Carbon_ETS2_Scope_Naphtha", "Naphtha used as fuel covered by ETS2 (1) or not (0)", 1),
    _scope("Carbon_ETS2_Scope_OtherFuels", "Other combustion fuels covered by ETS2 (1) or not (0)", 1),
    _scope("Carbon_ETS2_Scope_FleetDiesel", "Road diesel (fleet) covered by ETS2 (1) or not (0)", 1),
    _scope("Carbon_ETS2_Scope_Elec", "Purchased electricity covered by ETS2 (1) or not (0)", 0),
    _scope("Carbon_ETS2_Scope_Heat", "Purchased heat covered by ETS2 (1) or not (0)", 0),
    _legal("Carbon_ETS1_ThermalThresholdMW",
           "EU ETS1 threshold: total rated thermal input of combustion "
           "installations", 20, "MW", "Directive 2003/87/EC, Annex I",
           "Combustion of fuels falls under EU ETS above this size. The "
           "Baseline sheet compares it with the average fuel load, which is "
           "a lower bound for the rated input and not proof that a real site "
           "is below the threshold"),
)


_NGFS_BASIS = PriceBasis("USD", 2010, "real")
_NGFS_NOTE = ("Read by script from the IIASA scenario database: NGFS Phase V, "
              "model REMIND-MAgPIE 3.3-4.8, region EU 28, variable "
              "Price|Carbon, unit US$2010/t CO2; see docs/DATA_LOG.md, "
              "NGFS Phase V")
_NGFS_RAT = ("%s scenario = NGFS %s; one model for all three scenarios, "
             "with its own EU region (EU 28, that is with the United "
             "Kingdom); the country row for Belgium in the NGFS database "
             "holds the same prices. NGFS carbon prices are model shadow prices "
             "(marginal abatement costs), not market prices. Converted to EUR "
             "2025 on the Carbon sheet by the 2010 average USD per EUR rate, "
             "then euro-area HICP 2025/2010, and interpolated to annual "
             "values to 2055")
_NGFS_UNIT = "US$2010/tCO2"


def _ngfs(key, label, tier, y0, pts):
    rat = _NGFS_RAT % (tier, label)
    return (
        scalar("Carbon_NGFS_%s_Y0" % key, _SEC,
               "NGFS Price|Carbon, %s, 2025 (pre-timeline anchor)" % label,
               y0, _NGFS_UNIT, "Const_None", _NGFS_UNIT, _NGFS_BASIS,
               "Src_NGFSPhaseV", _S, rat, _NGFS_NOTE),
        series("Carbon_NGFS_%s" % key, _SEC,
               "NGFS Price|Carbon, %s, 2030-2055 points" % label, pts,
               _NGFS_UNIT, "Const_None", _NGFS_UNIT, _NGFS_BASIS,
               "Src_NGFSPhaseV", _S, rat, _NGFS_NOTE),
    )

_CP = _ngfs('CP', 'Current Policies', 'Low', 28.000025424,
      ((2030, 28.000025424),
       (2035, 28.000025424),
       (2040, 28.000025424),
       (2045, 28.000025424),
       (2050, 28.000025424),
       (2055, 28.000025424)))
_NDC = _ngfs('NDC', 'Nationally Determined Contributions (NDCs)', 'Central', 115.867226608,
      ((2030, 203.734427904),
       (2035, 203.858956224),
       (2040, 203.162804656),
       (2045, 201.54027992),
       (2050, 198.875512864),
       (2055, 195.041588)))
_NZ50 = _ngfs('NZ50', 'Net Zero 2050', 'High', 153.19648344,
      ((2030, 283.6971915680001),
       (2035, 497.5149928),
       (2040, 711.332794032),
       (2045, 925.150595152),
       (2050, 1042.06771872),
       (2055, 1064.558803616)))

INPUTS = INPUTS + (
    scalar("Carbon_NGFS_Y0Year", _SEC,
           "NGFS anchor year before the 2026 timeline start", 2025, "year",
           "Const_None", "year", NA, "Src_NGFSPhaseV", _S,
           "First NGFS point before the 2026 timeline start; anchors the "
           "2026-2029 interpolation", _NGFS_NOTE),
    _CP[0], _NDC[0], _NZ50[0], _CP[1], _NDC[1], _NZ50[1],
)

# --- other published prices: a cross-check on Notes, not used in a scenario
_CUR = PriceBasis("EUR", 0, "nominal")
_CROSS_RAT = ("Used only for the price cross-check on Notes (computed at "
              "build), not in a scenario. ")
_CROSS_NGFS = ("Read by script from the IIASA scenario database: NGFS Phase V, "
               "scenario Nationally Determined Contributions (NDCs), variable "
               "Price|Carbon, %s; see docs/DATA_LOG.md, NGFS Phase V")
_GCAM = _CROSS_NGFS % "model GCAM 6.0 NGFS, region EU-15"
_MESS = _CROSS_NGFS % ("model MESSAGEix-GLOBIOM 2.0-M-R12-NGFS, region Western "
                       "Europe")


def _cross_y0(id_, model, val, note):
    return scalar(id_, _SEC, "Cross-check: NDCs in the model %s, 2025" % model,
                  val, _NGFS_UNIT, "Const_None", _NGFS_UNIT, _NGFS_BASIS,
                  "Src_NGFSPhaseV", _S, _CROSS_RAT + "Same scenario as "
                  "Central, other model", note)


def _cross(id_, desc, pts, unit, conv, model_unit, basis, src, rat, note):
    return series(id_, _SEC, "Cross-check: " + desc, pts, unit, conv,
                  model_unit, basis, src, _S, _CROSS_RAT + rat, note)


INPUTS = INPUTS + (
    _cross_y0("Cross_GCAM_Y0", "GCAM", 8.13581919900001, _GCAM),
    _cross("Cross_GCAM_NDC", "NDCs in the model GCAM, 2030 and 2035",
           ((2030, 56.7923920609091), (2035, 61.9230143618182)), _NGFS_UNIT,
           "Const_None", _NGFS_UNIT, _NGFS_BASIS, "Src_NGFSPhaseV",
           "Same scenario as Central, other model", _GCAM),
    _cross_y0("Cross_MESSAGE_Y0", "MESSAGEix-GLOBIOM", 0.0, _MESS),
    _cross("Cross_MESSAGE_NDC",
           "NDCs in the model MESSAGEix-GLOBIOM, 2030 and 2035",
           ((2030, 52.2669122986155), (2035, 56.509289420143)), _NGFS_UNIT,
           "Const_None", _NGFS_UNIT, _NGFS_BASIS, "Src_NGFSPhaseV",
           "Same scenario as Central, other model", _MESS),
    _cross("Cross_ECB_ETS1", "EU ETS allowance price assumed by ECB staff",
           ((2026, 79.7), (2027, 86.6), (2028, 89.6), (2029, 92.9)),
           "EUR/tCO2", "Const_None", "EUR/tCO2", _CUR, "Src_ECBProj",
           "Deflated with Cross_ECB_HICP",
           "Table of technical assumptions, row \"EU Emissions Trading System "
           "1 (ETS1) allowances (EUR/tonne of CO2)\""),
    _cross("Cross_ECB_ETS2", "ETS2 allowance price assumed by ECB staff",
           ((2028, 55.1), (2029, 62.0)),
           "EUR/tCO2", "Const_None", "EUR/tCO2", _CUR, "Src_ECBProj",
           "The value for 2028 is that of the Commission's autumn forecast. "
           "Held at the 2029 level afterwards, because no official value for "
           "later years was found",
           "Table of technical assumptions, row \"EU Emissions Trading System "
           "2 (ETS2) allowances (EUR/tonne of CO2)\""),
    _cross("Cross_ECB_HICP", "euro-area HICP inflation projected by ECB staff",
           ((2026, 3.1), (2027, 3.1), (2028, 2.3), (2029, 2.0)),
           "per cent", "Const_PctToFrac", "%", NA, "Src_ECBProj",
           "Turns the two ECB price rows into EUR 2025",
           "Inflation table, row HICP"),
    _cross("Cross_EC_ETS1", "EU ETS price used by Commission staff, 2030 and "
           "2035", ((2030, 110), (2035, 140)),
           "EUR/tCO2", "Const_None", "EUR/tCO2", PriceBasis("EUR", 2023, "real"),
           "Src_SWD2026_616",
           "The document gives no price year for these two values. They are "
           "read as EUR 2023, the price year it states for its average of "
           "2031 to 2040 (EUR 150)",
           "Part 4, PDF page 82: \"assuming a carbon price of EUR 110 per "
           "tonne CO2e in 2030\"; Part 3, PDF page 247: \"increasing up to "
           "EUR 140 by 2035\""),
    scalar("Cross_PE_EnergyPart", _SEC,
           "Cross-check: energy and supply part of the Belgian electricity "
           "price, 2025, band 2 000 to < 20 000 MWh", 0.1025, "EUR/kWh",
           "Const_kWh_per_MWh", "EUR/MWh", PriceBasis("EUR", 2025, "nominal"),
           "Src_EurostatElecParts", _S,
           "Used only for the price cross-check on Notes (computed at "
           "build): what the saved electricity is worth if network charges "
           "and levies do not fall",
           "A|NRG_SUP|MWH2000-19999|EUR|BE|2025. With network costs and "
           "taxes without VAT the components add up to the price on "
           "Baseline"),
)
