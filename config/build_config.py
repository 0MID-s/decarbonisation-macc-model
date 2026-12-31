"""Fixed build settings (fixed created timestamp for reproducible output)."""
import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class BuildConfig:
    title: str
    subject: str
    author: str
    company: str
    version: str
    created: datetime.datetime
    timeline_start: int
    timeline_end: int
    macc_technique: str
    dropdown_source: str

    @property
    def timeline_years(self):
        return tuple(range(self.timeline_start, self.timeline_end + 1))


BUILD = BuildConfig(
    title="Maison Veritas - Decarbonisation Business Case and Carbon Cost Exposure Model",
    subject="Illustrative model, fictitious company, real public data",
    author="0MID-s",
    company="Maison Veritas (fictitious)",
    version="1.1.1",
    created=datetime.datetime(2026, 12, 31, 0, 0, 0),
    timeline_start=2026,
    timeline_end=2055,
    macc_technique="A",
    dropdown_source="name",
)

# Version log shown on Notes: (version, ISO date, change).
VERSION_LOG = (
    ("0.1.0", "2026-10-18",
     "Build tools, security controls and chart tests"),
    ("0.2.0", "2026-10-20",
     "Real data, company baseline, rates and carbon price paths"),
    ("0.3.0", "2026-10-25",
     "Measures engine, basis selector and MACC"),
    ("0.4.0", "2026-10-25",
     "Carbon cost exposure, scenarios and sensitivity"),
    ("1.0.0", "2026-10-25",
     "Dashboard, Disclosure, Checks, ReadMe, finished Cover and Notes, "
     "model walkthrough"),
    ("1.0.1", "2026-10-27", "Wording only; no value changed"),
    ("1.1.0", "2026-12-30",
     "Inputs checked again at their sources and corrected (NGFS region, "
     "Scope 2 years, power-price factor, discount rate, lighting and drive "
     "measures, allowance price); results changed. Dashboard shows both "
     "Scope 2 bases and the contract's part. New price cross-check. Details: "
     "docs/CHANGES_1.1.0.md"),
    ("1.1.1", "2026-12-31",
     "Texts and sources only; no value changed. The 2025 allowance price is "
     "cited to the Commission's carbon market report. Licence notes "
     "corrected. The label \"Cost of not acting\" now reads \"Carbon cost "
     "without the measures\""),
)

# Excel verification record shown on Notes. Only what has happened so far
# (docs/EXCEL_CHECKS.md).
EXCEL_RECORD = (
    "Versions up to 1.0.1: recalculated by script in Excel for Mac desktop "
    "(16.114 and 16.114.1, October 2026) in all 12 selector states. Every "
    "formula cell matched the stored value, without error values.",
    "Versions 1.1.0 and 1.1.1: not yet recalculated in Excel desktop. The "
    "stored values come from the Python reference model. A separate formula evaluator in "
    "Python gave the same values in all 12 selector states.",
    "Excel recalculates the workbook by itself when it opens it (full "
    "calculation on load is set in the file).",
    "Excel for the web: not verified.",
)
