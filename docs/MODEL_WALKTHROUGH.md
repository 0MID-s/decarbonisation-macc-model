# Maison Veritas model walkthrough

This note explains the whole model (version 1.1.1) in one reading. Three longer notes go step by step through the parts: `docs/walkthroughs/02-real-data-baseline.md`, `03-measures-macc.md` and `04-carbon-exposure-sensitivity.md`. Read this one first.

It assumes you know nothing about Excel or carbon finance. Plain words come first, then the formula, then the cell or name to click. Every number quoted below is read from the workbook in its default state (Market-based, Central, direct ETS Off) and is listed in the "Figures quoted" table at the end. A test rebuilds the workbook and fails if any quoted number drifts or if an unlisted number appears. Money is in real 2025 euros.

## Words used

- **Input**: a number typed once on the Inputs sheet, with a source or an "analyst assumption" label.
- **Defined name**: a label for a cell, such as `Rate_DiscountReal`. Type it in the Name Box (top left) to jump there.
- **NPV (net present value)**: all future money in and out, shrunk to today's value and added up. Positive means the measure earns more than the cost of money.
- **IRR (internal rate of return)**: the discount rate at which the NPV is exactly zero.
- **Payback**: years until the money put in has come back.
- **tCO2e**: tonnes of carbon dioxide equivalent.
- **Abatement cost**: net cost of avoiding one tonne. Negative means the measure saves money and carbon.
- **MACC**: marginal abatement cost curve. Measures sorted from cheapest to dearest per tonne; width is tonnes avoided, height is cost per tonne.
- **Scope 1 and 2**: direct emissions (fuel burnt) and purchased-electricity emissions.
- **Location-based (LB) and market-based (MB)**: two ways to count electricity emissions. LB uses the national grid average. MB uses the supplier or residual mix.
- **ETS1 and ETS2**: the EU carbon market for large installations, and a newer one charged on fuel suppliers.
- **Pass-through**: carbon cost paid upstream that shows up in the price you pay, here the power price.
- **ICP**: internal carbon price, a price a company sets itself to judge decisions. It is a lens, not a bill.
- **Real and nominal**: real money is in the purchasing power of one fixed year (2025). Nominal includes inflation.

## 1. The 2-minute pitch

Maison Veritas is a representative mid-sized Belgian chemicals manufacturer, built from official Eurostat sector statistics. It is a placeholder name; the data is real and cited, and every assumption is labelled.

The workbook answers two questions. First, which of six decarbonisation measures are worth doing, and in what order? Second, what will the company pay for carbon over the next ten years if it does nothing, and what if it acts?

The six measures are LED lighting, variable-speed drives, rooftop solar, a renewable electricity contract, a high-temperature heat pump and fleet electrification. Each gets an NPV, IRR, payback and a levelised abatement cost, and they are ranked on a MACC.

The headline results, in the default state:
- Market-based, the six measures abate `Dash_AbatedSel` = 2,747 tCO2e a year on average over 2027 to 2055, which is `Dash_Share` = 35.5% of Scope 1 and 2 emissions (`BL_S12_MB` = 7,732 tCO2e). The renewable electricity contract alone makes up `Dash_ContractShare` = 62.1% of that. Location-based, where the contract counts for nothing, the cut is `Dash_ShareLB` = 12.7% (`M_Total_tLB` = 1,021 tCO2e of `BL_S12_LB` = 8,012 tCO2e). Both have to be quoted together.
- Without the avoided carbon cost, the portfolio NPV is `Dash_NPVFin` = -EUR 286,055, so the measures cost more than they save. Adding the value of the avoided carbon cost lifts it to `Dash_NPVIncl` = EUR 1,947,767.
- Doing nothing costs `Dash_CostNotActing` = EUR 13,058,330 in carbon cost over 2026 to 2035, undiscounted. The six measures avoid only `Dash_CostAvoided` = EUR 1,351,368 of it, about a tenth: the contract does not change the bill, and the heat pump buys more electricity. Discounted, the figures are `Dash_CostNotActingDisc` = EUR 9,229,088 without and `Expo_DiscWith_Sel` = EUR 8,287,338 with the measures.
- The answer depends far more on which carbon price path comes true than on any technical input. Central is one NGFS scenario in one model, not a forecast. In the Low scenario the carbon cost without the measures is almost zero (`Expo_CumBAU_CP` = EUR 7,292), in High it is `Expo_CumBAU_NZ50` = EUR 25,832,859. With official EU price assumptions it is about a third of Central (Notes, Price cross-check).

Anyone can click a cell, follow it back to a cited source or an analyst assumption, and change an input to see every result update. There are no macros and no Data Tables.

## 2. Sheet-by-sheet tour

The tabs run in this order.

- **Cover**: title, version and the master check flag (`Chk_Master`, reads OK). Contents are hyperlinked.
- **ReadMe**: the model map and how to use the selectors, with links to trace a number.
- **Dashboard**: the one-page answer. Tiles for the headline figures (`Dash_NPVFin`, `Dash_NPVIncl`, `Dash_AbatedSel`, `Dash_CostNotActing`) with the share on both Scope 2 bases and the contract's part, the MACC, a bridge chart and a scenario chart. Click a tile to see its formula; it links to a named result elsewhere.
- **Inputs**: the only place with typed numbers. Each row has value, unit, price year, source id and status. The three yellow dropdowns are `Sel_Scenario`, `Sel_Basis` and `Sel_DirectETS`.
- **Sources**: the register of every source: dataset, URL, edition, retrieval date, licence note.
- **Baseline**: builds the firm. Firm value added (`BL_FirmVA`) over sector value added (`BL_SectorVA`) gives the scaling ratio `BL_RatioVA`, which shrinks sector energy use to one firm. Then it prices the energy and computes Scope 1 (`BL_Scope1` = 5,800 tCO2e) and Scope 2 on both bases (`BL_S2_LB` = 2,212 tCO2e, `BL_S2_MB` = 1,932 tCO2e).
- **Rates**: restates money into real 2025 euros using euro-area HICP, and derives the real discount rate `Rate_DiscountReal` = 6.2%.
- **Carbon**: Low, Central and High price paths to 2055, plus the market anchor and ETS2 parameters.
- **Measures**: the engine. One block per measure with cash-flow rows, discount factors, NPV, IRR, payback, abated tonnes and levelised cost.
- **MACC**: the sorted curve, tiers and the levelised reference line.
- **Exposure**: carbon cost by channel with and without acting, the bridge, and the ICP lens.
- **Sensitivity**: the price grid, rate strip, tornado, rank stability under higher hurdle rates.
- **Disclosure**: maps model outputs to IFRS S2 and revised ESRS E1 requirements. It states strength of support and never claims compliance.
- **Checks**: every reconciliation check, rolled up into `Chk_FailCount` and `Chk_Master`.
- **Notes**: scope, method choices, limitations, corrections, version log, Excel verification record.
- **Lists**: dropdown lists.

## 3. Key formulas

### NPV

What: all cash flows of a measure shrunk to today and added. The formula in words: each year's net financial cash flow times its discount factor, summed from year 0 (2026) to 2055. The factor for year n is 1 divided by (1 plus the rate) to the power n, and year 0 is not discounted. Click `M_LED_NPV` (= EUR 49,256) and trace its row on Measures. Why: it is the primary decision measure because it values size and timing together. Rate: `Rate_DiscountReal` = 6.2%.

### IRR

What: the rate that makes NPV zero. In words: the root of the NPV function, found by Excel's IRR. Click `M_LED_IRR` (= 10.0%) and `M_HP_IRR` (= -12.5%). Why it is secondary: cash flows that change sign more than once (replacement outlays) may have several roots, so the sheet prints a warning next to LED, VSD and Fleet (`M_LED_IRRFlag`). The contract has no upfront outlay, so IRR shows "n/a".

### Payback

Simple payback is the year the running total of undiscounted flows turns positive. Discounted payback does the same after discounting. The heat pump shows "Not within 2055" because it never pays back inside the horizon.

### Levelised abatement cost

In words: minus the NPV divided by the present value of the abated tonnes, using the same discount factors. Click `M_LED_LevCost` (= -EUR 253 per tCO2e) and `M_HP_LevCost` (= EUR 100 per tCO2e). Why levelised: measures with different lives and profiles land on one comparable number.

### Break-even carbon price

It is the same figure. It is the carbon price at which the measure's NPV including carbon value is exactly zero. It is closed form, so no Goal Seek is needed and it updates live. A check per measure (`M_Check_LED_BreakEven` and the others) recomputes the NPV including carbon value at that constant price from the yearly cash-flow and tonnes rows and confirms it is zero, so a wrong reference in the break-even formula would show as a failed check. Check: on market-based tonnes valued at one constant carbon price, the heat pump breaks even at about EUR 100 per tonne.

### MACC widths and heights

Width is abated tonnes a year on the selected basis; height is levelised cost. Measures are sorted by cost with a RANK-based helper block. The chart is a native Excel area chart on a date-style axis, so the blocks have vertical edges. Click `MACC_TotalAbatement` (= 2,748 tCO2e); a check (`Chk_TileVsMACC`) compares like with like: the MACC width total against the measures shown on the MACC (`MACC_Data_Eligible` = 1), and the Dashboard tile against the net sum of all six. The tile is that net sum, so a measure with negative abatement (for example a fleet with a very high EV consumption) lowers the tile but is left off the MACC, and the master check stays OK. The rule for being shown is one test used for both the flag and the width: a measure is on the MACC only if both the present value of its abated tonnes and its average annual tonnes are above zero (`M_LED_Eligible` and the other flags), so no block can have a negative width.

### Scope 2: LB versus MB selection

One selector, `Sel_Basis`, feeds a CHOOSE/IF that picks the grid factor. The two bases are calculated from the same activity data and are never added. Under LB the renewable contract abates nothing.

### Carbon price path anchoring

The cash carbon price starts at the observed 2025 allowance average (`Carbon_EUA_Avg2025` = EUR 73) and slides linearly to the NGFS path by the convergence year (`Carbon_ETS1_ConvYear`, 2030). The weights on NGFS rise in equal steps. NGFS prices are in 2010 US dollars; they are converted with the 2010 exchange rate and euro-area HICP (`Carb_USDtoEUR2025`).

### Pass-through netting

Electricity cost from carbon = purchased MWh times the official Belgian emission factor for carbon costs in power prices (`Pass_MEF`) times the pass-through rate times (ETS1 price minus the embedded 2025 allowance price). Only the change versus what the 2025 power price already holds is new. Under Low it is negative, because the Low price stays below the 2025 price.

### Cumulative and discounted exposure

Cumulative adds the undiscounted yearly bills in real 2025 euros (`Dash_CostNotActing` = EUR 13,058,330, undiscounted). Discounted applies the factors first (`Expo_DiscBAU_Sel`, same value as `Dash_CostNotActingDisc`). Use discounted to compare with NPVs. The Dashboard headline tile is the undiscounted cumulative sum over the exposure window only, 2026 to `Expo_LastYear` (2035), not the full timeline to 2055 that the NPVs use. Its label is a live formula that names the window from `Time_FirstYear` and `Expo_LastYear`, so it stays right if the window input changes.

### The bridge

It starts at the discounted do-nothing bill and steps down by each measure's discounted avoided cost, ending at "After acting". The heat pump is the biggest step (`Expo_DiscAvoided_HP` = EUR 616,935). A check (`Expo_Check_BridgeSums`) confirms the steps add up.

### The closed-form sensitivity grid and the tornado

NPV is a straight line in each price. Each grid cell is the centre NPV plus (energy multiplier minus 1) times the present value of energy volume plus (carbon multiplier minus 1) times the present value of gross carbon. The centre cell equals `Sens_PortfolioNPV`; `Sens_Check_GridCentre` confirms it. The rate strip recomputes NPV directly at each rate (`Sens_RateNPV_1` = EUR 2,942,456 at `Sens_Rate_1` = 4.2%). The tornado moves each driver alone and sorts by swing.

### The ICP lens

Scope 1 and 2 tonnes on the selected basis times the internal price (`Carbon_ICP_Level` = EUR 100). Discounted: do nothing `Expo_ICP_DiscBAU` = EUR 5,983,046, after acting `Expo_ICP_DiscWith` = EUR 4,131,944, avoided `Expo_ICP_DiscAvoided` = EUR 1,851,102. It is never added to cash totals and is not in the NPV.

### Chk_Master

It reads OK only if every group of checks passes. `Chk_FailCount` counts failures (0 now). Click `Chk_Master` on Cover or Checks.

## 4. Method choices and rejected alternatives

- **Representative firm, not a real company.** A real firm's report would be a one-off, and gaps in its disclosure would force guesses. A scaled sector firm lets every number be traced to Eurostat; real data can replace the Base inputs without changing a formula.
- **Levelised cost, not an annuity.** The annuity form is kept as an internal check only: equivalent annual cost divided by equivalent annual tonnes, both annualised with one capital recovery factor over the operating years, recomputed from the yearly rows. It equals the levelised cost before subsidy for any profile, so a gap means a broken row. Levelised cost handles replacements and residual values cleanly.
- **Closed form, not Data Tables.** Data Tables cannot be created in Excel for the web and cannot be authored by the library. Rejected: Goal Seek and Solver for the same reason.
- **Anchored carbon prices, not raw NGFS.** NGFS values are model shadow prices far from the traded price today. Rejected: using NGFS from year 0, or using the market price flat for ever.
- **Discounted headline for comparisons, undiscounted for the Dashboard tile.** The tile follows the common reading of "what we pay"; the discounted figure is shown beside it and used wherever NPV is compared.
- **Incremental capex for heat pump and fleet.** The firm needs a boiler and vans anyway. The full-capex NPV is a memo (`M_HP_NPVFullCapex`).
- **Real discount rate.** Cash flows are in constant 2025 euros, so the rate is real, derived with the Fisher formula from a nominal cost of capital (`Fin_CoC_ChemSpecialty` = 7.8%) and the expected inflation inside that same rate (`Fin_InflationLongRun` = 1.5%).
- **Avoiding new Excel functions.** No XLOOKUP, LET, LAMBDA or dynamic arrays, so older Excel and the web version behave the same.

## 5. Limitations

These mirror the Notes sheet.
- The firm is representative. Real site data would change every number.
- Many technology inputs are analyst assumptions, labelled as such on Inputs.
- The MACC is a screening, not an optimiser. Kesicki and Ekins (2012) criticise cost curves for leaving out interactions, uncertainty over time and non-financial costs. The stack applies measures in a fixed order, so the split of electricity tonnes between measures depends on that order.
- NGFS prices are scenario values, not forecasts. The USD to EUR conversion assumes the dollar kept its 2010 real value; the route through US consumer prices would give higher prices.
- Saved electricity is valued at the full average tariff. Part of the network charges and levies may not fall when less power is bought, so the results of solar and the two efficiency measures are upper values. If only the energy part could be saved, LED lighting would lose money and rank last (Notes, Price cross-check).
- The cost of capital is after tax, the cash flows are before tax.
- ETS2 was postponed once already. The model uses the start year now in law (`Carbon_ETS2_StartYear` = 2028).
- Two sensitivities on Notes are computed in Python at build time and are not live cells.
- The Disclosure sheet maps outputs to requirements; it is not a compliance statement.
- Versions 1.1.0 and 1.1.1 have not been recalculated in Excel desktop yet (section 7). Excel for the web: not verified.

## 6. Reviewer questions

### Q1. Why is year 0 not discounted?
Year 0 is 2026, when the money is spent; a cash flow today is worth its face value. Operating flows start at the end of year 1 and are discounted from there. See the discount-factor row on Measures.

### Q2. Why can a negative-cost measure be undone?
The cost is net of energy savings but leaves out staff time, downtime and project risk. VSD (`M_VSD_LevCost` = -EUR 760) and solar (`M_PV_LevCost` = -EUR 740) also value every saved MWh at the full average tariff. Negative means "worth testing first", not "free".

### Q3. Why does the green contract save no cash?
The marginal power plant sets the price whatever certificates the firm holds. The contract changes reported MB emissions, not the bill. `Expo_DiscAvoided_RC` is zero and `Expo_Check_ContractZero` enforces it. Its NPV is `M_RC_NPV` = -EUR 352,260 because it costs money for a reporting benefit.

### Q4. Why is the ICP not in the NPV?
It is a decision lens, not an invoice. Putting it into NPV would count carbon twice, once as cash exposure and once as a shadow price. It is shown separately (`Expo_ICP_DiscAvoided` = EUR 1,851,102).

### Q5. Why levelised rather than annuity?
Levelised divides the present value of net cost by the present value of tonnes, so replacements, residual values and different lives are handled in one step. The annuity form (equivalent annual cost / equivalent annual tonnes) is a cross-check of the same figure, reached through separate sums.

### Q6. What would change with real company data?
Replace the Base inputs (value added, energy use, fleet). Nothing else changes: every formula flows from them. Measure sizing, the stack and exposure all re-run.

### Q7. Why is the NPV negative without the avoided carbon cost and positive with it?
Cash only: `Dash_NPVFin` = -EUR 286,055. The heat pump alone is `M_HP_NPV` = -EUR 1,149,740 and outweighs the winners. Adding the discounted avoided carbon cost (`Sens_PVCarbon` = EUR 2,233,822) gives `Dash_NPVIncl` = EUR 1,947,767. The case rests on the carbon price.

### Q8. Why is the heat pump IRR negative?
Electricity is dear relative to gas for this firm, so the pump has a negative operating cash flow and a high incremental capex. `M_HP_IRR` = -12.5%, and even that comes only from the residual value credited in 2055. On market-based tonnes valued at one constant carbon price, it breaks even at about `M_HP_LevCost` = EUR 100 per tonne.

### Q9. Why is the carbon cost almost zero in the Low scenario?
In Low the allowance price stays below the 2025 level that power bills already contain, so the saving on electricity cancels the new cost on fuels. See `Expo_CumBAU_CP` = EUR 7,292 undiscounted and `Expo_DiscBAU_CP` = EUR 27,070 discounted.

### Q10. Why are LB and MB never added?
They count the same megawatt-hours in two ways. Adding double counts. The GHG Protocol asks for both side by side. Compare `BL_S2_LB` = 2,212 tCO2e with `BL_S2_MB` = 1,932 tCO2e.

### Q11. What does the Disclosure sheet deliberately not claim?
Compliance. It gives analyst classifications (Direct, Supports, Not covered) of how an output supports a requirement. The paragraph numbers were read in the standards. A firm of this size has no duty to report under the CSRD.

### Q12. How does the 12-state test work?
Two bases times three scenarios times direct ETS Off or On gives 12 states. The workbook is built in each, and every formula is re-evaluated by an independent evaluator and compared with the reference model. All checks must be TRUE.

### Q13. Why does the Dashboard show undiscounted cumulative cost?
It is the plain "what we pay" total (`Dash_CostNotActing` = EUR 13,058,330). The discounted equivalent (`Dash_CostNotActingDisc` = EUR 9,229,088) sits beside it and is the one to compare with NPVs. The label states which is which.

### Q14. Why is the discount rate real?
Cash flows are in constant 2025 euros. A nominal rate would be inconsistent and penalise long-lived projects. `Rate_DiscountReal` = 6.2%.

### Q15. Why take out this inflation rate and not current inflation?
The cost of capital comes from a table that contains its own expected euro inflation (`Fin_InflationLongRun` = 1.5%). Exactly that has to come out to get a real rate. Current inflation is shown on Rates as context only.

### Q16. Why are NGFS prices anchored to the market?
NGFS values are shadow prices. The path starts at `Carbon_EUA_Avg2025` = EUR 73 and converges to NGFS by 2030, so early years match what allowances trade at.

### Q17. ETS1 or ETS2?
Never both (`Expo_Check_ETSExclusive`). A normal manufacturer pays through its fuel supplier under ETS2. Direct ETS1 applies to large installations above a thermal threshold of `Carbon_ETS1_ThermalThresholdMW` = 20 MW. Fleet diesel is always ETS2.

### Q18. How do you do sensitivities without Data Tables?
NPV is linear in prices, so each cell is the centre plus a multiplier times a present value, in plain formulas. The centre cell equals `Sens_PortfolioNPV`.

### Q19. What is the biggest uncertainty?
The carbon price path. Compare `Expo_DiscBAU_CP` = EUR 27,070 with `Expo_DiscBAU_NZ50` = EUR 17,730,330 for do-nothing cost across the Low and High paths.

### Q20. What is wrong with the IRR for LED, VSD and Fleet?
Several sign changes mean the IRR may not be unique; the sheet flags it. For Fleet it is only `M_Fleet_IRR` = 0.7%. NPV is the decision measure.

### Q21. Is the MACC an optimiser?
No. It ranks by cost per tonne. It ignores budget limits, barriers and interactions beyond the stack. Ranking held at higher hurdle rates in the Sensitivity sheet (`Sens_RankStab_AnyChanged` is 0).

### Q22. How do you know the workbook is correct?
See section 7: an independent Python re-implementation, a formula-string evaluator, lint and scan tests, and 12 states. Versions up to 1.0.1 were also recalculated by script in Excel for Mac. Versions 1.1.0 and 1.1.1 have not been through that check yet.

## 7. How the model was verified

- **Independent reference model.** A pure-Python re-implementation computes every result. The cached value in each formula cell comes from it, not from the workbook.
- **compare_cached.** A small evaluator re-computes every workbook formula from its literal inputs and compares with the cached value. It refuses, rather than guesses, where Excel and Python differ (text in arithmetic, ranges as scalars, chained comparisons).
- **Lint and scan.** Tests check write discipline (no typed numbers outside Inputs), unit vocabulary, internal links and a security scan.
- **12 states.** The same comparison in all selector combinations, with every check TRUE.
- **Excel desktop scripted check.** Every version up to 1.0.1 was recalculated by script in Excel for Mac in all 12 states, with no mismatches and no error values (`docs/EXCEL_CHECKS.md`). Versions 1.1.0 and 1.1.1 have not been through this check yet. Their stored values come from the reference model and agree with the separate formula evaluator in all 12 states, and Excel recalculates the file by itself when it opens it.
- **This document.** A test rebuilds the workbook and checks every number below against it.

## Figures quoted

Rule: eur0 = thousands separators, no decimals, prefixed "EUR " (minus sign first when negative); t0 = thousands separators, no decimals, suffixed " tCO2e"; pct1 = one decimal, percent; int = plain integer.

| Name | Value as written | Rule |
|---|---|---|
| `Dash_NPVFin` | -EUR 286,055 | eur0 |
| `Dash_NPVIncl` | EUR 1,947,767 | eur0 |
| `Sens_PVCarbon` | EUR 2,233,822 | eur0 |
| `Dash_CostNotActing` | EUR 13,058,330 | eur0 |
| `Dash_CostNotActingDisc` | EUR 9,229,088 | eur0 |
| `Expo_DiscWith_Sel` | EUR 8,287,338 | eur0 |
| `Expo_DiscAvoided_Sel` | EUR 941,750 | eur0 |
| `Dash_CostAvoided` | EUR 1,351,368 | eur0 |
| `Dash_Share` | 35.5% | pct1 |
| `Dash_AbatedSel` | 2,747 tCO2e | t0 |
| `Dash_ContractShare` | 62.1% | pct1 |
| `Dash_ShareLB` | 12.7% | pct1 |
| `M_Total_tLB` | 1,021 tCO2e | t0 |
| `Expo_CumBAU_CP` | EUR 7,292 | eur0 |
| `Expo_CumBAU_NZ50` | EUR 25,832,859 | eur0 |
| `MACC_TotalAbatement` | 2,748 tCO2e | t0 |
| `BL_S12_MB` | 7,732 tCO2e | t0 |
| `BL_S12_LB` | 8,012 tCO2e | t0 |
| `BL_Scope1` | 5,800 tCO2e | t0 |
| `BL_S2_MB` | 1,932 tCO2e | t0 |
| `BL_S2_LB` | 2,212 tCO2e | t0 |
| `M_LED_NPV` | EUR 49,256 | eur0 |
| `M_VSD_NPV` | EUR 59,972 | eur0 |
| `M_PV_NPV` | EUR 1,183,893 | eur0 |
| `M_RC_NPV` | -EUR 352,260 | eur0 |
| `M_HP_NPV` | -EUR 1,149,740 | eur0 |
| `M_Fleet_NPV` | -EUR 77,175 | eur0 |
| `M_LED_IRR` | 10.0% | pct1 |
| `M_VSD_IRR` | 40.1% | pct1 |
| `M_PV_IRR` | 18.8% | pct1 |
| `M_HP_IRR` | -12.5% | pct1 |
| `M_Fleet_IRR` | 0.7% | pct1 |
| `M_LED_LevCost` | -EUR 253 | eur0 |
| `M_VSD_LevCost` | -EUR 760 | eur0 |
| `M_PV_LevCost` | -EUR 740 | eur0 |
| `M_RC_LevCost` | EUR 16 | eur0 |
| `M_HP_LevCost` | EUR 100 | eur0 |
| `M_Fleet_LevCost` | EUR 153 | eur0 |
| `Rate_DiscountReal` | 6.2% | pct1 |
| `Fin_CoC_ChemSpecialty` | 7.8% | pct1 |
| `Fin_InflationLongRun` | 1.5% | pct1 |
| `Carbon_EUA_Avg2025` | EUR 73 | eur0 |
| `Carbon_ICP_Level` | EUR 100 | eur0 |
| `Carbon_ETS2_StabPrice` | EUR 45 | eur0 |
| `Expo_ICP_DiscBAU` | EUR 5,983,046 | eur0 |
| `Expo_ICP_DiscWith` | EUR 4,131,944 | eur0 |
| `Expo_ICP_DiscAvoided` | EUR 1,851,102 | eur0 |
| `Expo_DiscBAU_CP` | EUR 27,070 | eur0 |
| `Expo_DiscBAU_NZ50` | EUR 17,730,330 | eur0 |
| `Expo_DiscAvoided_HP` | EUR 616,935 | eur0 |
| `Sens_RateNPV_1` | EUR 2,942,456 | eur0 |
| `Sens_Rate_1` | 4.2% | pct1 |
| `Carbon_ETS1_ThermalThresholdMW` | 20 | int |

