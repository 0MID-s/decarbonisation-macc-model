# Changes in version 1.1.0 (30 December 2026)

Version 1.1.1 (31 December 2026) changes no value. It cites the 2025 allowance price to the Commission's carbon market report, corrects the licence notes, and renames "Cost of not acting" to "Carbon cost without the measures", because the six measures avoid only a part of that cost.

Every sourced input behind a result was checked again on 29 and 30 December 2026. Two of them could only be checked against earlier downloads (see the end). Several values were wrong or came from the wrong year, region or edition. They are corrected, and the results changed. Money is in real euros of 2025.

## Opening the workbook

The file opens with stored values for the default settings (market-based, Central, direct EU ETS off). They come from the Python reference model, and a separate formula evaluator gives the same value for every formula in all 12 combinations of the settings. No recalculation is needed to read them. Excel recalculates the whole file by itself when it opens it, because the file asks for that. In Protected View, or in a viewer that does not calculate, the stored values are shown.

Version 1.1.0 has **not** been recalculated in Excel desktop yet. To run that check on a Mac with Excel: `.venv/bin/python tools/excel_check.py`.

## Corrected inputs

| Input | Up to 1.0.1 | 1.1.0 | Reason and source |
|---|---|---|---|
| NGFS carbon prices, region (example: Central 2030, US$2010) | "OECD & EU (R5)", 216.91 | "EU 28", 203.73 | The old region also contains the United States and other countries. Same model and scenario. NGFS Phase V, IIASA database |
| Emission factor for carbon costs in power prices, t/MWh | 0.3607 (own figure) | 0.37 | Official factor for Belgium. Commission Communication C/2026/196 |
| Belgian grid factor, g/kWh | 154 (2022) | 155 (2024) | The energy data are of 2024. EEA |
| Belgian residual mix, g/kWh | 171.01 (2025) | 131.73 (2024) | The energy data are of 2024. AIB |
| Lighting share of electricity | 6% (all US manufacturing) | 3.7% (US chemical industry) | EIA, MECS 2022, table 5.2 |
| Compressors where a drive can still be added | 50% (own figure) | 25% | EU reference document on energy efficiency (2009) |
| Life of variable-speed drives | 15 years | 8 years | Commission Recommendation (EU) 2019/1658 |
| Inflation taken out of the cost of capital | 2.0% (ECB target) | 1.5% | The euro rate in Damodaran's table contains 1.5%. The real rate rises from 5.70% to 6.22% |

Unchanged values with a better source: the 2025 allowance price (EUR 73.43; source replaced again in version 1.1.1), the ETS2 rules (read in the texts in force), the LED life, the saving of a drive, and the paragraph numbers on the Disclosure sheet (read in the standards).

## Results before and after

Direct EU ETS off. "Without" is the carbon cost without the measures, "avoided" is what the six measures save.

| Carbon cost 2026–2035, undiscounted, EUR | 1.0.1 without | 1.0.1 avoided | 1.1.0 without | 1.1.0 avoided |
|---|---|---|---|---|
| Low | -308,443 | 389,144 | 7,292 | 432,508 |
| Central | 13,870,507 | 1,473,267 (10.6%) | 13,058,330 | 1,351,368 (10.3%) |
| High | 24,090,407 | 2,311,053 (9.6%) | 25,832,859 | 2,323,366 (9.0%) |

| Central | 1.0.1 | 1.1.0 |
|---|---|---|
| Cut in Scope 1 and 2, market-based, average 2027–2055 | 3,219 of 8,204 t (39.2%) | 2,747 of 7,732 t (35.5%) |
| of which the renewable electricity contract | 2,194 t (68%) | 1,705 t (62%) |
| Cut in Scope 1 and 2, location-based | 1,039 of 8,000 t (13.0%) | 1,021 of 8,012 t (12.7%) |
| Cut in Scope 1 | 20.1% | 20.1% |
| Net present value, without the avoided carbon cost | -72,399 | -286,055 |
| Net present value, with avoided carbon cost | 2,519,250 | 1,947,767 |

| Measure (market-based) | NPV 1.0.1 | NPV 1.1.0 | EUR/t 1.0.1 | EUR/t 1.1.0 | IRR 1.1.0 |
|---|---|---|---|---|---|
| Variable-speed drives | 156,074 | 59,972 | -722 | -760 | 40.1% |
| Rooftop solar | 1,296,040 | 1,183,893 | -591 | -740 | 18.8% |
| LED lighting | 95,185 | 49,256 | -220 | -253 | 10.0% |
| Renewable electricity contract | -368,799 | -352,260 | 12 | 16 | none |
| Heat pump | -1,177,292 | -1,149,740 | 106 | 100 | -12.5% |
| Electric vans | -73,606 | -77,175 | 148 | 153 | 0.7% |

The rank by abatement cost is the same as before. It rests on valuing saved electricity at the full tariff (see below).

The market-based cut fell because the residual mix of 2024 is lower than that of 2025, so the contract replaces less carbon. The Low case is now almost zero instead of negative, because the EU price in that scenario is slightly higher; it still stays below the 2025 price that power bills already contain.

## New in the workbook

- The Dashboard shows the cut on both Scope 2 bases with tonnes, the part of the renewable electricity contract, and the avoided cost beside the carbon cost without the measures.
- Notes has a price cross-check. The carbon cost without the measures (Central: EUR 13,058,330) is EUR 2,161,588 with the same NGFS scenario in the model GCAM, EUR 1,771,800 in MESSAGEix-GLOBIOM and EUR 4,229,576 with official EU price assumptions.
- The same section tests the value of saved electricity. The model uses the full average tariff (161.5 EUR/MWh). With the energy and supply part alone (102.5, Eurostat) rooftop solar is worth EUR 467,015, drives EUR 24,650 and LED lighting EUR -37,872; LED lighting then ranks last.
- Notes explains that the rank follows the abatement cost only, that the contract has no IRR, and that the IRR of the heat pump comes only from its residual value.
- The reference model returned 0 or 1 for the number of changed ranks where the sheet counts them. The two now agree in every case.

## Not checked at the server

The JRC servers are closed until 3 January 2027. The solar yield (PVGIS) and the heat temperature split (JRC study) were checked against the files downloaded on 19 and 21 October 2026, whose SHA-256 still match.
