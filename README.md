# Maison Veritas: Decarbonisation Business Case and Carbon Cost Exposure Model

An Excel decarbonisation business case for an illustrative European mid-sized manufacturer. It appraises six decarbonisation measures, ranks them by abatement cost on a marginal abatement cost curve (MACC), and quantifies the company's carbon cost exposure for 2026–2035, with and without acting, under low, central and high carbon price scenarios.

<p><img src="docs/images/cover.png" width="100%" alt="One contract is 62% of the emissions cut, or none of it. Drawing: the same six measures as two bars, 2,747 tonnes a year market-based and 1,021 tonnes location-based, with a dashed hole where the contract was."></p>

**One renewable electricity contract, which buys Guarantees of Origin, makes 62% of the emissions cut in market-based reporting and none of it in location-based reporting. It avoids no carbon cost.** The company is synthetic, and the 62% follows from the assumption that the contract covers all the electricity it still buys.

"Maison Veritas" is a fictitious company. The sector statistics behind it are real. The baseline is a representative Belgian chemicals manufacturer (NACE C20) built from official Eurostat statistics. Its energy use is scaled from chemicals and pharmaceuticals together (C20 and C21). Every input is either cited to a published source or labelled as an analyst assumption with its rationale.

**Download the workbook:** see the [releases page](../../releases). The file is `maison_veritas.xlsx`, with live formulas, native charts and no macros. This text describes version 1.1.1, which corrects texts and sources and changes no value. [`docs/CHANGES_1.1.0.md`](docs/CHANGES_1.1.0.md) lists what changed in version 1.1.0, with the results before and after.

## Results (version 1.1.1)

Money is in real euros of 2025. Default settings: Central scenario, no direct EU ETS coverage.

| Carbon cost 2026–2035, undiscounted | Low | Central | High |
|---|---|---|---|
| Without the measures | €0.01m | €13.06m | €25.83m |
| With the six measures | -€0.43m | €11.71m | €23.51m |
| Avoided | €0.43m | €1.35m (10%) | €2.32m (9%) |

| Yearly emissions cut, average 2027–2055 | Market-based | Location-based |
|---|---|---|
| Scope 1 and 2 | 2,747 of 7,732 t CO₂e (35.5%) | 1,021 of 8,012 t CO₂e (12.7%) |
| of which the renewable electricity contract | 1,705 t (62% of the cut) | 0 t |
| Scope 1 alone | 20.1% | 20.1% |

- **The cut in emissions and the carbon cost do not move together.** The renewable electricity contract makes up most of the market-based cut. It adds a small price for the certificates, and it does not lower the carbon cost in the power bill. The six measures therefore avoid only a tenth of the Central carbon cost.
- **Why the Low case is almost zero:** its carbon price (€29 from 2030) stays below the 2025 allowance price (€73) that power bills already contain, so cheaper power cancels the new carbon cost on fuels.
- **Net present value of the six measures to 2055:** -€0.29m without and €1.95m with the avoided carbon cost (Central). With the official EU price assumptions, held flat after their last year, it is €0.26m; Low gives €0.36m and High €6.03m. Official prices give less than Low because the heat pump replaces gas with electricity. With them the carbon price in power bills rises from €73 to €146 per tonne by 2035; in Low it falls to €29. That outweighs the higher price on gas (€56 against €29).
- **Rank by abatement cost, market-based:** variable-speed drives, rooftop solar, LED lighting, renewable electricity contract, heat pump, electric vans. The IRR of the five investments runs from -12.5% (heat pump) to 40.1% (variable-speed drives). The contract is a purchase without upfront outlay and has no IRR.
- **Central is one scenario in one model, not a forecast.** It is the NGFS scenario "Nationally Determined Contributions" in the model REMIND-MAgPIE. For the carbon cost without the measures, the same scenario gives €2.2m in the model GCAM and €1.8m in MESSAGEix-GLOBIOM. Official EU price assumptions (ECB and Commission staff) give €4.2m.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/cost-curve-dark.png">
  <img src="docs/images/cost-curve.png" width="100%" alt="Without avoided carbon costs, only 5% of the market-based cut saves money. Drawing: the abatement cost curve, one block for each of the six measures, as wide as its tonnes a year and as high as its cost per tonne.">
</picture>
</p>

In the model, three measures save money even without the avoided carbon cost: variable-speed drives, rooftop solar and LED lighting. In location-based reporting they are 16% of the cut (164 of 1,021 t a year), mainly because the contract then counts as zero.

## What the model does

| Area | Content |
|---|---|
| Baseline | Energy use by carrier; Scope 1, Scope 2 (location-based and market-based, reported side by side and never summed). Scope 3 is not included |
| Measures | Rooftop solar, heat pump, LED lighting, fleet electrification, renewable electricity contract, variable-speed drives |
| Appraisal | Yearly cash flows, NPV, IRR, payback, abatement cost (€/tCO₂e) and break-even carbon price for each measure |
| MACC | Variable-width bar chart and a ranked "what to do first" table, switchable between location-based and market-based |
| Carbon exposure | 2026–2035 carbon cost through EU ETS2 on fuels and EU ETS pass-through in electricity prices, plus an internal carbon price shown as a separate lens. NGFS-based scenarios; direct EU ETS coverage as a toggle |
| Sensitivity | NPV grids for discount rate, energy prices and carbon price (plain formulas, no Data Tables), a tornado chart and MACC rank stability |
| Disclosure | Outputs mapped to IFRS S2 and ESRS E1, each rated Direct / Supports / Not covered |
| Checks | Reconciliation checks rolled up into a master OK / ERROR flag shown on the Cover and the Dashboard |

Three dropdowns change the whole workbook: emissions basis, carbon price scenario, and direct EU ETS coverage.

## Workbook structure

16 sheets: Cover · ReadMe · Dashboard · Inputs · Sources · Baseline · Rates · Carbon · Measures · MACC · Exposure · Sensitivity · Disclosure · Checks · Notes · Lists.

The colour key separates inputs, formulas and links. Each result traces back through live formulas to an input, and each input to an entry on the Sources sheet or a labelled assumption. Notes covers the method choices, limitations (including the standard MACC critiques) and the version log.

## Data sources

Eurostat (energy prices, energy balances, air emissions, business statistics), European Environment Agency, AIB European Residual Mixes, UK DESNZ conversion factors, JRC PVGIS, Danish Energy Agency technology catalogues, PBL SDE++, RVO, NGFS scenarios (via IIASA), ECB, US Energy Information Administration, Damodaran (NYU Stern), the energy administration of Wallonia, the EU Publications Office and the European Commission. The full register, with editions, URLs and retrieval dates, is on the Sources sheet and in [`docs/DATA_LOG.md`](docs/DATA_LOG.md).

All data and figures belong to their original publishers and are used with attribution. Most publishers allow reuse with credit. There are two exceptions: AIB reserves all rights, and the terms of the Walloon administration were not read because its site did not answer. The model uses one figure from each and names its source. Eurostat is not responsible for the figures calculated here from its data. The licence note for each source is on the Sources sheet. Downloaded source files are not redistributed in this repository.

## Licence

The code and documentation are released under the [MIT licence](LICENSE). The licence covers only the code and documentation, not the third-party data described above.

## How it is built and verified

The workbook is generated by a deterministic, offline Python build (XlsxWriter). The same inputs always produce the same file.

- **Independent reference model:** `checkmodel/` re-implements the whole model in pure Python. Every formula's stored value comes from it, and the tests compare the two cell by cell.
- **Excel recalculation:** `tools/excel_check.py` opens a throwaway copy in Excel desktop and recalculates every formula in all 12 selector combinations. Version 1.0.1 passed with 0 mismatches. **Versions 1.1.0 and 1.1.1 have not been through this check yet.** Their stored values come from the reference model, and a separate formula evaluator in `qa/` gives the same value for all 12,337 formulas in each of the 12 combinations. The file tells Excel to recalculate when it opens.
- **Tests:** 746 unit and integration tests, covering formula lint, provenance, check behaviour (each check must be able to fail, and must not fail on valid inputs), and walkthrough figures that must match the workbook.
- **Security:** a default-deny scan of the file package (no macros or external links), allowlisted source domains, and hash-pinned dependencies. See [`docs/SECURITY.md`](docs/SECURITY.md).
- **Compatibility:** version 1.0.1 was verified in Excel desktop. Not verified in Excel for the web.

The verification record is in [`docs/EXCEL_CHECKS.md`](docs/EXCEL_CHECKS.md).

**Use of AI:** Claude, an AI model, helped with the code, the analysis and the texts.

<details>
<summary><b>Run it yourself</b></summary>

Requires Python 3.9+. Dependencies are hash-pinned. See [`docs/SECURITY.md`](docs/SECURITY.md) for the full install procedure.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes --only-binary :all: --no-deps -r requirements.txt

.venv/bin/python build.py                              # -> dist/maison_veritas.xlsx
.venv/bin/python -m unittest discover -s tests -t .    # full test suite (about 15 minutes)
```

`build.py --dataset fixtures` builds a synthetic test workbook, marked with a SYNTHETIC banner.

</details>

<details>
<summary><b>Repository layout</b></summary>

| Path | Contents |
|---|---|
| `build.py` | Build entry point and build gate (fails if the master check is not OK) |
| `config/` | Inputs, sources register, measures catalogue, disclosure mapping |
| `xl/` | Sheet builders, charts, styles and layout |
| `checkmodel/` | Independent Python reference model |
| `qa/` | Formula lint, evaluator, package scan, read-back |
| `tools/` | Source download and parsing (allowlisted domains), Excel desktop check |
| `docs/` | Model walkthrough, data log, Excel checks, security notes |
| `tests/` | Test suite |

</details>

For a plain-language explanation of every sheet, formula and method choice, start with [`docs/MODEL_WALKTHROUGH.md`](docs/MODEL_WALKTHROUGH.md).

## Limitations

This is an illustrative model, not advice for a real company. It is pre-tax and ex-VAT, treats measures as independent of each other apart from their shared use of electricity, and uses NGFS shadow prices converted to euros. Four points matter most:

- The firm is scaled from the average of Belgian chemicals and pharmaceuticals. It therefore burns naphtha (31% of its Scope 1 emissions), which is an effect of the sector average.
- Saved electricity is valued at the full average tariff. Part of the network charges and levies may stay. If only the energy part could be saved, solar would be worth €0.47m instead of €1.18m and LED lighting would lose money and rank last.
- Carbon costs in purchased heat are not modelled.
- The cost of capital is after tax, the cash flows are before tax.

The Notes sheet lists all limitations.
