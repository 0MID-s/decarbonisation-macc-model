"""The results quoted in the README, the change notes and the three part
walkthroughs equal the reference model, and the README never shows the
market-based cut without the other basis and the contract's part."""
import os
import unittest

import build
from checkmodel.exposure_reference import (compute_exposure,
                                           official_price_paths)
from checkmodel.measures_reference import compute_measures, energy_part_case
from checkmodel.outputs_reference import compute_outputs
from checkmodel.sensitivity_reference import compute_sensitivity
from config.build_config import BUILD
from config.inputs import INPUTS
from qa.formula_eval import compare_cached

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = (("Low", "CP"), ("Central", "NDC"), ("High", "NZ50"))
PARTS = ("02-real-data-baseline.md", "03-measures-macc.md",
         "04-carbon-exposure-sensitivity.md")


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def _m(x):
    """Millions with two decimals, minus sign before the euro sign."""
    return "%s€%.2fm" % ("-" if x < 0 else "", abs(x) / 1e6)


class DocsFiguresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        state = ("Market-based", "Central")
        cls.out = compute_outputs(INPUTS, state[0], state[1], "Off")
        cls.expo = compute_exposure(INPUTS, state[0], state[1], "Off")
        cls.meas = compute_measures(INPUTS, state[0], state[1])
        cls.sens = compute_sensitivity(INPUTS, state[0], state[1], "Off")
        cls.readme = _read("README.md")
        cls.changes = _read("docs", "CHANGES_1.1.0.md")

    def _has(self, text, *items):
        for x in items:
            self.assertIn(x, text)

    def test_readme_costs(self):
        c = [self.expo.scen[k].cum for _n, k in KEYS]
        for key in ("total_bau", "total_with", "avoided"):
            for x in c:
                self._has(self.readme, _m(x[key]))
        self._has(self.readme,
                  "| Without the measures | %s |" % " | ".join(
                      _m(x["total_bau"]) for x in c),
                  "version %s" % BUILD.version,
                  "-€0.29m without and €1.95m with")
        self.assertEqual(_m(self.out.npv_fin), "-€0.29m")
        self.assertEqual(_m(self.out.npv_incl), "€1.95m")
        npv = {s: compute_outputs(INPUTS, "Market-based", s, "Off").npv_incl
               for s in ("Low", "High")}
        x = compute_exposure(INPUTS, "Market-based", "Central", "Off",
                             paths={"NDC": official_price_paths(INPUTS)})
        official = self.out.npv_fin + sum(
            d * a for d, a in zip(x.df, x.scen["NDC"].avoided))
        self._has(self.readme, "it is %s; Low gives %s and High %s" % (
            _m(official), _m(npv["Low"]), _m(npv["High"])))
        self._has(_read("docs", "walkthroughs", PARTS[2]),
                  "EUR {:,.0f}. For that".format(official))

    def test_readme_shows_both_scope2_bases_and_the_contract(self):
        for basis in ("Market-based", "Location-based"):
            s12, t, share, _rc = self.out.bases[basis]
            self._has(self.readme, "{:,.0f} of {:,.0f} t CO₂e ({:.1%})".format(
                t, s12, share))
        self._has(self.readme, "{:,.0f} t ({:.0%} of the cut)".format(
            self.out.contract_sel, self.out.contract_share))
        e = self.expo
        cut = 1 - ((e.t_stat_with[4] + e.t_fleet_with[4])
                   / (e.t_stat_bau[4] + e.t_fleet_bau[4]))
        self._has(self.readme, "| Scope 1 alone | {0:.1%} | {0:.1%} |".format(
            cut))

    def test_readme_explains_the_low_case(self):
        self._has(self.readme, "Why the Low case is almost zero")
        # the reason given holds in every year
        self.assertTrue(all(p < self.expo.embedded_eua
                            for p in self.expo.scen["CP"].ets1))
        self.assertLess(abs(self.expo.scen["CP"].cum["total_bau"]), 10000)

    def test_rank_and_irr(self):
        order = {k: r for k, r in zip(
            (m.key for m in self.meas.measures), self.meas.ranks)}
        self.assertEqual(sorted(order, key=order.get),
                         ["VSD", "PV", "LED", "RC", "HP", "Fleet"])
        self._has(self.readme, "variable-speed drives, rooftop solar, LED "
                  "lighting, renewable electricity contract, heat pump, "
                  "electric vans")
        irr = [m.irr for m in self.meas.measures if not isinstance(m.irr, str)]
        self.assertEqual(len(irr), 5)
        self._has(self.readme, "{:.1%} (heat pump) to {:.1%}".format(
            min(irr), max(irr)))

    def test_change_notes(self):
        for _n, k in KEYS:
            c = self.expo.scen[k].cum
            self._has(self.changes, "{:,.0f}".format(c["total_bau"]),
                      "{:,.0f}".format(c["avoided"]))
        for m in self.meas.measures:
            irr = "none" if isinstance(m.irr, str) else "{:.1%}".format(m.irr)
            row = " | {:,.0f} | ".format(m.npv)
            line = [x for x in self.changes.splitlines()
                    if row in x and x.endswith("| %s |" % irr)
                    and "| {:.0f} |".format(m.lev) in x]
            self.assertEqual(len(line), 1, m.key)
        self._has(self.changes, "**not** been recalculated in Excel desktop")

    def test_value_of_saved_electricity(self):
        case, _npv, order = energy_part_case(INPUTS)
        self.assertEqual(order[-1], "LED")
        for k in case:
            self._has(self.changes, "EUR {:,.0f}".format(case[k][0]))
        self._has(self.readme, "%s instead of %s" % (
            _m(case["PV"][0]), _m(self.meas.by_key("PV").npv)))

    def test_part_walkthroughs(self):
        base, meas, expo = (_read("docs", "walkthroughs", p) for p in PARTS)
        led, hp = self.meas.by_key("LED"), self.meas.by_key("HP")
        rate = self.sens.rate
        self._has(base, "{:.2%}".format(rate), "{:.2f}".format(
            self.expo.scen["NDC"].ets1[4]))
        self._has(meas, "{:.3%}".format(rate), "{:,.0f}".format(led.npv),
                  "{:,.0f}".format(led.capex), "{:.2f}".format(led.lev),
                  "{:,.0f}".format(-hp.npv),
                  "{:.1f} EUR/tCO2e".format(self.meas.ref_price))
        for m in self.meas.measures:
            self._has(meas, ": {:+.0f}".format(m.lev))
        for _n, k in KEYS:
            s = self.expo.scen[k]
            self._has(expo, "| {:.2f} ({:.2f}) | {:.2f} ({:.2f}) |".format(
                *(x / 1e6 for x in (s.disc["total_bau"], s.cum["total_bau"],
                                    s.disc["total_with"],
                                    s.cum["total_with"]))))
        self._has(expo, "{:,.0f}".format(self.sens.npv_incl),
                  "{:,.0f}".format(self.sens.npv_fin),
                  "{:,.0f}".format(self.expo.scen["NDC"].bau_pt[4]))

    def test_formula_count(self):
        data, _ = build.build_bytes("main", build.load_dataset("config"))
        bad, n = compare_cached(data)
        self.assertEqual(bad, [])
        self._has(self.readme, "all {:,} formulas".format(n))
        self._has(_read("docs", "EXCEL_CHECKS.md"),
                  "({:,} formula cells each)".format(n))

    def test_number_of_tests(self):
        n = unittest.TestLoader().discover(
            os.path.join(ROOT, "tests"), top_level_dir=ROOT).countTestCases()
        self._has(self.readme, "**Tests:** %d unit" % n)

    def test_no_result_of_an_earlier_version_is_left(self):
        old = ("39.2%", "13,870,507", "13.87", "2,519,250", "72,399",
               "8,204", "5.70%", "5.697%", "0.3607", "226.18", "95,185")
        texts = {"README.md": self.readme,
                 "MODEL_WALKTHROUGH.md": _read("docs",
                                               "MODEL_WALKTHROUGH.md")}
        for p in PARTS:
            texts[p] = _read("docs", "walkthroughs", p)
        bad = [(n, o) for n, t in texts.items() for o in old if o in t]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
