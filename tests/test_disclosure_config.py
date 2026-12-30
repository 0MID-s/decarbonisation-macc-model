"""Disclosure mapping data tests (plan 05-06, D-01 to D-05)."""
import io
import unittest

import openpyxl

import build
from checkmodel.exposure_reference import STATES
from checkmodel.outputs_reference import linked_value
from config import disclosure as d
from config.security import host_allowed

DEFAULT = ("Market-based", "Central", "Off")


class DisclosureConfig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data, _ = build.build_bytes("main", build.load_dataset("config"))
        wb = openpyxl.load_workbook(io.BytesIO(data))
        cls.names = set(wb.defined_names.keys())
        cls.refs = " | ".join(r.reference for r in d.DISCLOSURE_ROWS)

    def test_strength_and_status_values(self):
        for r in d.DISCLOSURE_ROWS:
            self.assertIn(r.strength, ("Direct", "Supports", "Not covered"), r)
            self.assertIn(r.status, d.STATUSES, r)

    def test_every_reference_was_read(self):
        """The regulation was read in the Official Journal, so no row is
        flagged any more; only the 2025 amendments of IFRS S2 were read as a
        summary."""
        for r in d.DISCLOSURE_ROWS:
            if r.standard.startswith("ESRS"):
                self.assertEqual(r.status, "Verified", r.reference)
                self.assertIn("Official Journal", r.status_note)
            if r.status == "Verified (amendment summary only)":
                self.assertTrue(r.reference.startswith("29(a)"), r.reference)
        self.assertIn("6(a)-(b)", [r.reference for r in d.DISCLOSURE_ROWS])

    def test_ref_ids(self):
        for r in d.DISCLOSURE_ROWS:
            if r.status == "n/a":
                self.assertEqual(r.ref_id, "")
            else:
                self.assertIn(r.ref_id, d.STD_REFS, r)
        for ref in d.STD_REFS.values():
            self.assertTrue(host_allowed(ref.url), ref.url)
            self.assertRegex(ref.retrieved, r"^2026-1[02]-\d\d$")

    def test_required_references_present(self):
        s2 = [r.reference for r in d.DISCLOSURE_ROWS
              if r.standard == "IFRS S2"]
        for ref in ("14", "15", "16", "17-21", "22", "29(a)(v)", "29(e)",
                    "29(f)(i)", "29(f)(ii)"):
            self.assertTrue(any(ref in x for x in s2), ref)
        esrs = [r.reference for r in d.DISCLOSURE_ROWS
                if r.standard.startswith("ESRS")]
        for ref in ("E1-1", "E1-7", "E1-8", "E1-10", "E1-11"):
            self.assertTrue(any(x.startswith(ref) for x in esrs), ref)
        for r in d.DISCLOSURE_ROWS:
            if r.standard.startswith("ESRS") and "energy" in r.requirement.lower():
                self.assertTrue(r.reference.startswith("E1-7"), r)

    def test_not_covered_topics(self):
        nc = [r for r in d.DISCLOSURE_ROWS if r.strength == "Not covered"]
        self.assertGreaterEqual(len(nc), 5)
        text = " ".join(r.requirement.lower() + " " + r.reference for r in nc)
        for topic in ("scope 3", "physical", "governance", "remuneration",
                      "assurance"):
            self.assertIn(topic, text)
        assur = [r for r in nc if "assurance" in r.requirement.lower()]
        self.assertEqual(assur[0].status, "n/a")
        self.assertEqual(assur[0].reference, d.NONE)

    def test_paraphrase_bound(self):
        for r in d.DISCLOSURE_ROWS:
            self.assertLessEqual(len(r.requirement), 160, r.requirement)
            for q in ('"', "'", "“", "”", "‘", "’"):
                self.assertNotIn(q, r.requirement)

    def test_output_names_exist_and_link(self):
        for r in d.DISCLOSURE_ROWS:
            for n in r.output_names:
                self.assertIn(n, self.names, n)
        for n in d.value_names():
            self.assertIn(n, d.OUTPUT_UNITS, n)
            self.assertIsNotNone(linked_value(n, DEFAULT), n)

    def test_values_defined_in_every_state(self):
        for st in STATES[:3]:
            for n in d.value_names():
                linked_value(n, st)

    def test_legal_basis_is_the_official_journal(self):
        ref = d.STD_REFS["Std_ESRS_Rev2026"]
        self.assertIn("2026/1563", ref.title)
        self.assertTrue(ref.url.startswith("https://data.europa.eu/eli/"))
        self.assertNotIn("not machine-readable", ref.status_note)
        self.assertIn("twice, location-based and market-based",
                      d.STD_REFS["Std_GHGP_Scope2"].status_note)

    def test_numbering_agrees_with_the_rows(self):
        """Ranges in the numbering table hold the paragraphs used in the
        rows. The last range of the first set ends at 70, not 69."""
        first = {t[1].split(" ")[0]: t[1] for t in d.NUMBERING}
        self.assertEqual(first["E1-9"], "E1-9 (paras 64-70)")
        for r in d.DISCLOSURE_ROWS:
            dr = r.set1_equivalent.split(" ")[0]
            if dr in first:
                self.assertEqual(r.set1_equivalent.replace("(", "(paras "),
                                 first[dr], r.reference)
        rev = {t[2].split(" ")[0]: [int(x) for x in t[2].split("paras ")[1]
                                    .rstrip(")").split("-")]
               for t in d.NUMBERING}
        for r in d.DISCLOSURE_ROWS:
            if not r.standard.startswith("ESRS E1"):
                continue
            dr, par = r.reference.split(" ")[0], r.reference.split(" ")[2]
            if dr in rev:
                num = int(par.split("(")[0].split("-")[0])
                self.assertTrue(rev[dr][0] <= num <= rev[dr][1], r.reference)

    def test_no_e1_5_energy(self):
        for r in d.DISCLOSURE_ROWS:
            if r.standard.startswith("ESRS"):
                self.assertFalse(r.reference.startswith("E1-5")
                                 and "energy" in r.requirement.lower())


if __name__ == "__main__":
    unittest.main()
