"""Finance section inputs: HICP, 2010 USD per EUR rate, cost of capital.

Values are copied from the reviewed entries in docs/DATA_LOG.md.
"""
import datetime
from typing import Tuple

from config._helpers import NA, EUR2025_NOM, Status, scalar  # noqa: F401
from config.schema import PriceBasis, Source

_D = datetime.date(2026, 10, 19)
_SEC = "Finance"
_S = Status.SOURCED
_EUROSTAT_LIC = ("Eurostat: reuse for commercial or non-commercial purposes "
                 "is authorised if the source is acknowledged; changes must "
                 "be stated, and Eurostat is not responsible for them. Some "
                 "data, for example of the United States, are not for "
                 "commercial reuse")

SOURCES = (
    Source("Src_EurostatHICP", "Eurostat",
           "HICP annual data, average index (prc_hicp_aind), CP00 all-items, "
           "euro area, 2015=100",
           "https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_aind/default/table",
           "annual averages 2010-2025, fetched 2026-10-19 "
           "(sha256 in docs/DATA_LOG.md)", _D, _EUROSTAT_LIC),
    Source("Src_EurostatFlash", "Eurostat",
           "Euro indicators release: euro area annual inflation, "
           "September 2026",
           "https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-16102026-ap",
           "euro indicator release 2-16102026-AP (September 2026)", _D,
           _EUROSTAT_LIC),
    Source("Src_EurostatFX", "Eurostat",
           "Euro/ECU exchange rates, annual data (ert_bil_eur_a), US dollar "
           "per euro, annual average",
           "https://ec.europa.eu/eurostat/databrowser/view/ert_bil_eur_a/default/table",
           "annual averages, fetched 2026-10-19 (sha256 in "
           "docs/DATA_LOG.md)", _D, _EUROSTAT_LIC),
    Source("Src_Damodaran",
           "Aswath Damodaran, NYU Stern School of Business (Damodaran "
           "Online)",
           "Cost of Capital by Industry Sector, Europe (waccEurope.xls), "
           "sheet Industry Averages, column Cost of Capital (Euros)",
           "https://pages.stern.nyu.edu/~adamodar/pc/datasets/waccEurope.xls",
           "January 2026 update; date updated 2026-01-05; sha256 in "
           "docs/DATA_LOG.md", datetime.date(2026, 12, 29),
           "Damodaran Online: the author wants the data widely used, with "
           "no strings attached; acknowledgement is welcome but optional"),
)  # type: Tuple[Source, ...]


def _hicp(year, val, rationale=""):
    return scalar("Fin_HICP_EA_%d" % year, _SEC,
                  "Euro-area HICP all-items, annual average index, %d "
                  "(2015=100)" % year,
                  val, "index", "Const_None", "index", NA,
                  "Src_EurostatHICP", _S, rationale,
                  "Address A|INX_A_AVG|CP00|EA|%d, flag none "
                  "(docs/DATA_LOG.md, Src_EurostatHICP)" % year)


_R2025 = ("The model runs in real EUR 2025 prices; euro inputs priced "
          "in another year are restated with the ratio HICP 2025 / HICP "
          "year on the Rates sheet. Euro-area (not Belgian) HICP is used "
          "because DEA, RVO and EU legal amounts are euro-area or EU "
          "figures")

INPUTS = (
    _hicp(2010, 93.14, "Base year of the NGFS US$2010 conversion; EUR "
          "2010 values are restated to EUR 2025 by HICP 2025 / HICP 2010"),
    _hicp(2019, 104.80), _hicp(2020, 105.06), _hicp(2021, 107.78),
    _hicp(2022, 116.82), _hicp(2023, 123.15), _hicp(2024, 126.07),
    _hicp(2025, 128.75, _R2025),
    scalar("Fin_InflationLongRun", _SEC,
           "Expected euro inflation contained in the nominal cost of "
           "capital",
           1.5, "per cent", "Const_PctToFrac", "%", NA, "Src_Damodaran",
           _S,
           "A nominal rate must be deflated with the inflation it contains. "
           "The source turns its US dollar rate into a euro rate with 1.5% "
           "expected euro inflation and 2.5% US inflation, so 1.5% gives "
           "back its real rate. Deflating with the ECB target of 2% would "
           "take out more inflation than was put in",
           "waccEurope.xls, sheet Industry Averages, cell C16 "
           "(\"Expected inflation rate in Euros\")"),
    scalar("Fin_HICP_EA_Sep2026", _SEC,
           "Euro-area annual HICP inflation, September 2026 (context)",
           3.8, "per cent", "Const_PctToFrac", "%", NA, "Src_EurostatFlash",
           _S,
           "Re-read 2026-10-20 (see docs/DATA_LOG.md). Context only: "
           "the 2026 energy-driven spike; shown on Rates as context, not used "
           "in any calculation (the model uses "
           "Fin_InflationLongRun) and not varied on the Sensitivity sheet",
           "Transcribed: Eurostat euro indicator release 2-16102026-AP "
           "(16 October 2026), euro area 3.8% in September 2026 (Belgium "
           "4.5%); docs/DATA_LOG.md, Context figures and dates"),
    scalar("Fin_FX_USDperEUR_2010", _SEC,
           "US dollar per euro, 2010 annual average (NGFS conversion)",
           1.3257, "USD per EUR", "Const_None", "USD per EUR",
           PriceBasis("EUR", 2010, "nominal"), "Src_EurostatFX", _S,
           "NGFS US$2010 prices are divided by this "
           "2010 average rate to give EUR 2010, then restated to EUR 2025 "
           "with euro-area HICP (combined factor about 1.0427 EUR 2025 per "
           "US$2010). Limitation: the route assumes the dollar kept its "
           "2010 real value against the euro; the route through US consumer "
           "prices gives a factor of about 1.31, so prices about 25% higher "
           "(computed from Eurostat data, see docs/DATA_LOG.md; tested as "
           "the NGFS currency conversion route driver in the Sensitivity "
           "tornado)",
           "Address A|AVG|NAC|USD|2010, flag none (docs/DATA_LOG.md, "
           "Src_EurostatFX)"),
)

_NOTE = ("waccEurope.xls, sheet Industry Averages, column Cost of Capital "
         "(Euros), date updated 2026-01-05. US$ column: ")

INPUTS = INPUTS + (
    scalar("Fin_CoC_ChemSpecialty", _SEC,
           "Cost of capital, Chemical (Specialty), Europe, Euros column (base)",
           7.811, "per cent", "Const_PctToFrac", "%", NA, "Src_Damodaran", _S,
           "A mid-sized C20 household-products firm is closer to specialty "
           "chemicals than to basic petrochemicals. Nominal cost of capital in "
           "euros (92 firms), converted to a real rate on the Rates sheet with "
           "the inflation that the source itself assumes (1.5%). Basic 5.144% "
           "(58 firms) and Diversified 7.608% (7 firms) are memo rows; total "
           "market without financials 6.594% for context. It is an after-tax "
           "cost of capital applied to cash flows before tax, and it holds no "
           "size or illiquidity premium, so it is a low rate for a firm of "
           "this size",
           _NOTE + "8.873%"),
    scalar("Fin_CoC_ChemBasic", _SEC,
           "Cost of capital, Chemical (Basic), Europe, Euros column (memo)",
           5.144, "per cent", "Const_PctToFrac", "%", NA, "Src_Damodaran", _S,
           "Memo row, not used in the base case",
           _NOTE + "6.180%"),
    scalar("Fin_CoC_ChemDiversified", _SEC,
           "Cost of capital, Chemical (Diversified), Europe, Euros column (memo)",
           7.608, "per cent", "Const_PctToFrac", "%", NA, "Src_Damodaran", _S,
           "Memo row, not used in the base case",
           _NOTE + "8.668%"),
)
