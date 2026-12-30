"""Value and provenance tests for the Finance and Carbon prices sections."""
import os
import re
import unittest

from config.inputs import INPUTS
from config.sources import SOURCES
from config.schema import Status

BY_ID = {r.id: r for r in INPUTS}
FIN = [r for r in INPUTS if r.section == "Finance"]
CAR = [r for r in INPUTS if r.section == "Carbon prices"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FinanceTests(unittest.TestCase):
    def test_count_and_hicp(self):
        self.assertGreaterEqual(len(FIN), 11)
        exp = {2010: 93.14, 2019: 104.80, 2020: 105.06, 2021: 107.78,
               2022: 116.82, 2023: 123.15, 2024: 126.07, 2025: 128.75}
        for y, v in exp.items():
            r = BY_ID["Fin_HICP_EA_%d" % y]
            self.assertEqual((r.published_value, r.model_unit, r.source_id),
                             (v, "index", "Src_EurostatHICP"))

    def test_inflation_and_fx(self):
        r = BY_ID["Fin_InflationLongRun"]
        self.assertEqual((r.published_value, r.model_unit, r.source_id),
                         (1.5, "%", "Src_Damodaran"))
        self.assertEqual(BY_ID["Fin_HICP_EA_Sep2026"].published_value, 3.8)
        for i in ("Fin_InflationLongRun", "Fin_HICP_EA_Sep2026"):
            self.assertEqual(BY_ID[i].status, Status.SOURCED, i)
        r = BY_ID["Fin_FX_USDperEUR_2010"]
        self.assertEqual(r.published_value, 1.3257)
        self.assertEqual(r.price_basis.label, "EUR 2010 nominal")

    def test_deflator_is_the_one_inside_the_nominal_rate(self):
        """The euro rate is the source's US$ rate (8.873%) with 2.5% US
        inflation swapped for 1.5% euro inflation. Deflating with the same
        1.5% must give back the real rate of the US$ column."""
        euro = BY_ID["Fin_CoC_ChemSpecialty"]
        self.assertIn("8.873%", euro.note)
        infl = BY_ID["Fin_InflationLongRun"].published_value / 100.0
        real_euro = (1.0 + euro.published_value / 100.0) / (1.0 + infl) - 1.0
        real_usd = 1.08873 / 1.025 - 1.0
        self.assertAlmostEqual(real_euro, real_usd, delta=1e-5)

    def test_no_bls_or_ecb_fx(self):
        ids = set(BY_ID)
        self.assertFalse([i for i in ids if i.startswith("Fin_USCPI")])
        self.assertNotIn("Fin_EURUSD_2025", ids)
        for s in SOURCES:
            self.assertNotIn("bls.gov", s.url)

    def test_transcribed_notes(self):
        self.assertTrue(BY_ID["Fin_HICP_EA_Sep2026"].note.startswith(
            "Transcribed"))
        # machine-read values carry their address in the source table
        for r in FIN:
            if r.source_id in ("Src_EurostatHICP", "Src_EurostatFX"):
                self.assertIn("Address A|", r.note)
                self.assertIn("docs/DATA_LOG.md", r.note)


class CarbonTests(unittest.TestCase):
    def test_eua(self):
        r = BY_ID["Carbon_EUA_Avg2025"]
        self.assertEqual(r.published_value, 73.43)
        self.assertIn("73.45", r.note)
        # recomputed from the exchange's file, so no longer an assumption
        self.assertEqual((r.status, r.source_id),
                         (Status.SOURCED, "Src_EEXAuctions"))
        with open(os.path.join(ROOT, "docs", "DATA_LOG.md")) as f:
            log = f.read()
        sec = log[log.index("## Src_EEXAuctions"):]
        sec = sec[:sec.index("\n## ", 5)]
        self.assertIn("37baf2b0175624e3c420f0d6ca265b14da0d6e48f4b3d459a18f"
                      "cacaf0a2a6d8", sec)
        # volume and mean price per auction type, as printed in the log
        rows = re.findall(r"^\| (?:EU|Germany|Poland|Northern Ireland) \| "
                          r"(\d+) \| ([\d,]+) \| ([\d.]+) \|$", sec, re.M)
        self.assertEqual(sum(int(n) for n, _, _ in rows), 213)
        vol = [float(v.replace(",", "")) for _, v, _ in rows]
        mean = (sum(v * float(p) for v, (_, _, p) in zip(vol, rows))
                / sum(vol))
        self.assertAlmostEqual(mean, r.published_value, delta=0.005)
        self.assertEqual(r.price_basis.label, "EUR 2025 nominal")

    def test_ets2_values(self):
        exp = {"Carbon_ETS2_StartYear": 2028,
               "Carbon_ETS2_StartYearEnacted": 2027,
               "Carbon_ETS2_StabPrice": 45, "Carbon_ETS2_StabMonths": 2,
               "Carbon_ETS2_StabRelease": 20,
               "Carbon_ETS2_StabReleaseExtra": 20,
               "Carbon_ETS2_TripleTrigger": 3,
               "Carbon_ETS2_TripleRelease": 150,
               "Carbon_ETS1_ThermalThresholdMW": 20}
        for i, v in exp.items():
            self.assertEqual(BY_ID[i].published_value, v, i)
        self.assertEqual(BY_ID["Carbon_ETS2_StabPrice"].price_basis.label,
                         "EUR 2020 real")
        self.assertEqual(BY_ID["Carbon_ETS2_StartYear"].source_id,
                         "Src_Reg2026_667")
        self.assertEqual(BY_ID["Carbon_ETS2_StabReleaseExtra"].source_id,
                         "Src_Dec2026_2402")

    def test_scope_flags(self):
        for k in ("Gas", "LPG", "Naphtha", "OtherFuels", "FleetDiesel"):
            self.assertEqual(BY_ID["Carbon_ETS2_Scope_" + k].published_value, 1)
        for k in ("Elec", "Heat"):
            self.assertEqual(BY_ID["Carbon_ETS2_Scope_" + k].published_value, 0)

    @staticmethod
    def data_log_outcomes():
        """Outcome per legal id, parsed from the DATA_LOG table "Legal
        texts" (WR-04: no hand-kept copy of the set)."""
        with open(os.path.join(ROOT, "docs", "DATA_LOG.md")) as f:
            log = f.read()
        start = log.index("## Legal texts\n")
        end = log.find("\n## ", start)
        section = log[start:end if end > 0 else len(log)]
        out = {}
        for m in re.finditer(r"^\| ((?:Carbon|Base)_[^|]*?) \| "
                             r"(VERIFIED|NOT READ|MISMATCH)", section, re.M):
            cell, outcome = m.group(1), m.group(2)
            ids = [x.strip() for x in cell.split(",")]
            stem = ids[0].rsplit("_", 1)[0]
            for x in ids:
                full = x if not x.startswith("_") else stem + x
                if full in out:
                    raise AssertionError("duplicate DATA_LOG row for " + full)
                out[full] = outcome
        return out

    def test_legal_status_follows_data_log(self):
        legal = [r for r in CAR if r.id.startswith(("Carbon_ETS2_", "Carbon_ETS1_"))]
        self.assertGreaterEqual(len(legal), 15)
        outcomes = self.data_log_outcomes()
        verified = {i for i, o in outcomes.items() if o == "VERIFIED"}
        # every legal record has a logged outcome, and Sourced <=> VERIFIED
        self.assertLessEqual({r.id for r in legal}, set(outcomes))
        for i in outcomes:
            self.assertIn(i, BY_ID, "DATA_LOG row for unknown id " + i)
        sourced = {i for i in outcomes if BY_ID[i].status is Status.SOURCED}
        self.assertEqual(sourced, verified)
        # since version 1.1.0 every legal value was read in the text in force
        self.assertEqual(verified, set(outcomes))
        for r in legal:
            self.assertEqual(r.status, Status.SOURCED, r.id)
            self.assertTrue(r.source_id, r.id)
            self.assertTrue(r.note.startswith("Text read 2026-12-29: "), r.id)
            self.assertIn("docs/DATA_LOG.md", r.note, r.id)
            for old in ("Unverified", "Transcribed", "as enacted",
                        "supplied by the author"):
                self.assertNotIn(old, r.rationale + r.note, r.id)

    # DATA_LOG sections that log a source under a heading, not its Src_ id
    LOG_SECTION_ALIASES = {}  # type: dict

    def test_every_sourced_input_is_logged(self):
        """WR-04, repo-wide: no Sourced record without a logged trace in
        DATA_LOG, by record id, source id or the source's log section."""
        with open(os.path.join(ROOT, "docs", "DATA_LOG.md")) as f:
            log = f.read()
        missing = []
        for r in INPUTS:
            if r.status is not Status.SOURCED:
                continue
            keys = (r.id, r.source_id, self.LOG_SECTION_ALIASES.get(r.source_id))
            if not any(k and k in log for k in keys):
                missing.append(r.id)
        self.assertEqual(missing, [])

    def test_legal_quotes_hold_the_input_values(self):
        """Each number is found again in the quote logged for it."""
        with open(os.path.join(ROOT, "docs", "DATA_LOG.md")) as f:
            log = f.read()
        words = {"Carbon_ETS2_StartYear": "postponed until 2028",
                 "Carbon_ETS2_StartYearEnacted": "From 2027",
                 "Carbon_ETS2_StabPrice": "exceeds a price of EUR 45",
                 "Carbon_ETS2_StabMonths": "two consecutive months",
                 "Carbon_ETS2_StabRelease": "20 million allowances",
                 "Carbon_ETS2_StabReleaseExtra": "20 million more allowances",
                 "Carbon_ETS2_TripleTrigger": "more than three times",
                 "Carbon_ETS2_TripleRelease": "150 million allowances",
                 "Carbon_ETS1_ThermalThresholdMW": "exceeding 20 MW",
                 "Base_NRG_IncludesC21": "NACE Divisions 20 and 21"}
        for i, w in words.items():
            row = [ln for ln in log.splitlines()
                   if ln.startswith("| %s | VERIFIED" % i)]
            self.assertEqual(len(row), 1, i)
            self.assertIn(w, row[0], i)

    def test_count(self):
        self.assertGreaterEqual(len(CAR), 16)


# Values typed from docs/DATA_LOG.md, sections "NGFS Phase V" and "Damodaran
# Europe" (threat T-02-36).
NGFS_LOG = {
    "CP": (28.000025424, (28.000025424, 28.000025424, 28.000025424,
                          28.000025424, 28.000025424, 28.000025424)),
    "NDC": (115.867226608, (203.734427904, 203.858956224, 203.162804656,
                            201.54027992, 198.875512864, 195.041588)),
    "NZ50": (153.19648344, (283.6971915680001, 497.5149928, 711.332794032,
                            925.150595152, 1042.06771872, 1064.558803616)),
}
NGFS_YEARS = (2030, 2035, 2040, 2045, 2050, 2055)


class NGFSAndDamodaranTests(unittest.TestCase):
    def test_ngfs_values_match_data_log(self):
        self.assertEqual(BY_ID["Carbon_NGFS_Y0Year"].published_value, 2025)
        for k, (y0, pts) in NGFS_LOG.items():
            s = BY_ID["Carbon_NGFS_" + k + "_Y0"]
            self.assertEqual(s.published_value, y0)
            r = BY_ID["Carbon_NGFS_" + k]
            self.assertEqual(r.series, tuple(zip(NGFS_YEARS, pts)))
            for x in (s, r):
                self.assertEqual(x.source_id, "Src_NGFSPhaseV")
                self.assertEqual(x.published_unit, "US$2010/tCO2")
                self.assertEqual(x.price_basis.label, "USD 2010 real")
                self.assertEqual(x.status, Status.SOURCED)

    def test_ngfs_source_pins_model_and_region(self):
        src = [s for s in SOURCES if s.id == "Src_NGFSPhaseV"][0]
        self.assertIn("REMIND-MAgPIE 3.3-4.8", src.dataset)
        # the EU region of the model, not the R5 aggregate that also holds
        # the United States, Japan and other OECD countries
        self.assertIn("region EU 28", src.dataset)
        self.assertNotIn("OECD", src.dataset)
        self.assertIn("Price|Carbon", src.dataset)

    def test_ngfs_values_match_data_log_table(self):
        with open(os.path.join(ROOT, "docs", "DATA_LOG.md")) as f:
            log = f.read()
        sec = log[log.index("### NGFS Phase V"):log.index("## Src_Damodaran")]
        self.assertIn("EU 28", sec)
        for label, key in (("Current Policies", "CP"),
                           ("Nationally Determined Contributions (NDCs)", "NDC"),
                           ("Net Zero 2050", "NZ50")):
            row = [ln for ln in sec.splitlines()
                   if ln.startswith("| %s |" % label)]
            self.assertEqual(len(row), 1, label)
            vals = [float(x) for x in row[0].strip("| ").split(" | ")[1:]]
            y0, pts = NGFS_LOG[key]
            self.assertEqual(tuple(vals), (y0,) + pts, label)

    def test_damodaran_values(self):
        exp = {"Fin_CoC_ChemSpecialty": 7.811, "Fin_CoC_ChemBasic": 5.144,
               "Fin_CoC_ChemDiversified": 7.608}
        for i, v in exp.items():
            r = BY_ID[i]
            self.assertEqual((r.published_value, r.model_unit,
                              r.source_id, r.conversion_ref),
                             (v, "%", "Src_Damodaran", "Const_PctToFrac"))
            self.assertTrue(r.note.startswith("waccEurope.xls"))
        self.assertIn("8.873%", BY_ID["Fin_CoC_ChemSpecialty"].note)
        self.assertIn("1.5%", BY_ID["Fin_CoC_ChemSpecialty"].rationale)

    def test_no_currency_adjustment(self):
        self.assertNotIn("Fin_CoC_CurrencyAdj", BY_ID)


if __name__ == "__main__":
    unittest.main()
