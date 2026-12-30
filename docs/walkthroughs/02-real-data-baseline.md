# Walkthrough, part 1: the real-data baseline

This note explains the baseline of version 1.1.0, in plain words. Every number below is copied from the built workbook (`dist/maison_veritas.xlsx`) or from the input config. The cell or input id is named next to it, so you can click and check.

Two words used throughout:
- **Input**: a number typed in once on the Inputs sheet, with its source.
- **Formula**: a cell that calculates from inputs. Change an input and every formula that uses it updates.

## What this part contains

**Inputs.** The one place where every number lives. Each row has the published value, its unit, a conversion factor, the model value, the price year, the source id and a status (sourced or analyst assumption). Blue-on-yellow cells are typed inputs. Nothing else in the workbook contains a typed number.

**Sources.** The register of where the data comes from: Eurostat (company and energy statistics), the EEA and AIB (electricity emission factors), UK DESNZ (fuel emission factors), NGFS via IIASA (carbon prices), Damodaran (cost of capital) and others. Each source has a dataset name, URL, edition, retrieval date and licence note.

**Baseline.** Builds "Maison Veritas" as a representative Belgian chemicals firm (NACE C20, 50 to 249 staff). It takes the size-class value added (Baseline D9, EUR 2,536.48 m) and divides by the number of firms (D7, 110) to get one firm's value added (D11, EUR 23.06 m). It divides by the sector value added (D15, EUR 25,831.28 m) to get a scaling ratio (D16, 0.000893, named `BL_RatioVA`). That ratio shrinks the whole sector's energy use to one firm: total 40,200 MWh (E28). Then it prices the energy and computes emissions: Scope 1 of 5,800 tCO2e (D70) and Scope 2 of 2,211.5 tCO2e location-based (D83) or 1,931.9 tCO2e market-based (E83).

**Rates.** Two jobs. First, it restates money from other price years into EUR 2025 using the euro-area price index (HICP), so every euro amount is comparable. Second, it derives the discount rate (Rates D23 to D25): a nominal cost of capital of 7.811% (`Fin_CoC_ChemSpecialty`) becomes a real rate of 6.22% (`Rate_DiscountReal`).

**Carbon.** Three carbon price paths to 2055 (Low, Central, High), each converted into EUR 2025, plus the 2025 EU allowance (EUA) price used as a market reference and the ETS2 parameters (start year 2028, which fuels are covered). Each path has an "anchor-year check" row that reads OK or ERROR (explained below).

**Notes.** What the model does not do or cannot know: limitations, exclusions, the NGFS licence wording, and every input that was transcribed by hand.

## How to trace a number

### 1. Scope 2, market-based (Baseline E83 = 1,931.9 tCO2e)
1. Click Baseline E83. It is `=SUM(E81:E82)`: purchased electricity plus purchased heat.
2. E81 is `=BL_Elec_MWh*E80`: 12,016 MWh times the factor in E80.
3. E80 is `=EF_ResidualMB` = 0.13173 tCO2e/MWh, the Belgian residual mix of 2024. Go to the Inputs sheet, row `EF_ResidualMB`. The Source ID column says `Src_AIBResidualMix`.
4. On the Sources sheet, `Src_AIBResidualMix` names the Association of Issuing Bodies residual-mix file and its URL.

### 2. Firm gas use (Baseline E21 = 15,502 MWh)
1. E21 is `=D21*BL_RatioVA`: sector gas (D21, 17,365,524 MWh) times the scaling ratio (D16, 0.000893).
2. `BL_RatioVA` is firm value added over sector value added (D16 = `BL_FirmVA/BL_SectorVA`).
3. Both come from Eurostat inputs on the Inputs sheet (`Base_SBS_*` rows from the structural business statistics). The sector gas figure comes from the Eurostat energy balance rows (source `Src_EurostatEnergyBalance`).

### 3. Central carbon price in 2030 (Carbon R34 = EUR 212.44 per tCO2)
1. Carbon R34 (column R is the year 2030) is the interpolation formula for the Central path (named `Path_Carbon_NDC`, N34:AQ34). It reads two helper rows above it: R32 (the year to use) and R33 (which NGFS point comes just before that year).
2. The NGFS points ("anchors") for Central sit in rows 28 to 31. Row 28 holds the anchor years (D28 to J28), row 31 the prices in EUR 2025. E31 = 212.44 is the 2030 point.
3. E31 comes from E30 times the HICP ratio (D13, 1.3823). E30 comes from E29 times D12 (1 divided by 1.3257 US dollars per euro, 0.7543).
4. E29 = US$203.73 per tonne (2010 dollars) links to the Inputs series `Carbon_NGFS_NDC` (Inputs rows 129 to 131), source `Src_NGFSPhaseV` (NGFS Phase V, model REMIND-MAgPIE 3.3-4.8, region EU 28).
5. Combined conversion factor: D14 = 1.0427 (`Carb_USDtoEUR2025`).

## Why these choices

**Value added as the yardstick.** The sector data covers a whole country. To shrink it to one firm, I need a size measure that fits money-making activity. Value added (revenue minus bought-in goods) tracks how much a firm does, better than headcount. The energy balance covers both chemicals (C20) and pharmaceuticals (C21), so the sector value added is the sum of both (D15). The C20-only ratio (D17, 0.002588) and a turnover-based ratio (D19, 0.001237) are shown as memos.

**MWh on a net calorific value (NCV) basis.** Gas can be measured with or without the energy in the water vapour of the flue gas. Gross (GCV) includes it, net (NCV) does not. Eurostat energy balances use NCV. Gas prices are quoted on GCV. The model converts using the ratio of 1.108 (D43). Mixing the two would overstate gas use by about 11%.

**Why the air-accounts cross-check does not match exactly.** Eurostat's air emissions accounts for the sector, scaled to one firm, give 8,402 tCO2e (D74). My bottom-up combustion figure is 5,754 tCO2e (D68), 68% of that (D76). The accounts include process emissions (for example ammonia and nitric acid plants) and other gases that a household-products firm would not have. So the gap is expected, and the model does not force a match.

**Why location-based and market-based Scope 2 are never added.** They are two ways of reporting the same electricity. Location-based uses the national grid average (`EF_GridLB`, 0.155 tCO2e/MWh). Market-based uses the supplier or residual mix (`EF_ResidualMB`, 0.13173). Adding them would count the same megawatt-hours twice. The GHG Protocol asks for both to be reported side by side. Baseline row 87 gives one total per basis.

**Real versus nominal money, EUR 2025 and the Fisher formula.** Nominal money includes inflation. Real money is measured in the purchasing power of one fixed year (here 2025). The model works in real EUR 2025, so the discount rate must be real too. Damodaran's cost of capital is nominal. The Fisher formula converts: real = (1 + nominal) / (1 + inflation) - 1. With nominal 7.811% and the 1.5% euro inflation that Damodaran's table itself contains (`Fin_InflationLongRun`), real = 6.22% (Rates D25). Versions up to 1.0.1 took out the ECB target of 2.0% instead, which is more inflation than was put in. Memo rows show the Basic (3.59%, D26) and Diversified (6.02%, D27) chemical groups.

**Why NGFS prices are converted with the 2010 exchange rate and then euro-area inflation.** The NGFS price is in 2010 US dollars. Step one: divide by 1.3257 US dollars per euro, the 2010 average (Eurostat), to get 2010 euros. Step two: multiply by euro-area HICP 2025 over 2010 (D13, 1.3823) to get 2025 euros. Combined factor 1.0427 (D14). The limitation: this assumes the dollar kept its 2010 real value against the euro. The route through US consumer prices gives a factor of about 1.31, so prices about 25% higher. It is computed from Eurostat data in docs/DATA_LOG.md and tested in the tornado. NGFS prices are also model shadow prices (the carbon price needed for the model to hit its target), not market prices.

**The EUA anchor.** An EUA is one EU Emissions Trading System allowance, the right to emit one tonne of CO2. The 2025 average price (`Carbon_EUA_Avg2025`, EUR 73.43, Inputs G105, shown on Carbon D48) sits beside the scenarios as a market reference. Gaps (market minus NGFS 2025 value): Low +44.23, Central -47.39, High -86.31 (Carbon D49 to D51). A positive gap means the market is above the scenario; a negative gap means the scenario is above the market. The NGFS paths on this sheet are not adjusted to the market price; the Exposure sheet builds paths that start at it. The 73.43 is the mean clearing price of the 213 EU auctions that EEX held in 2025, computed from the exchange's own file.

**Why the NGFS point years are fixed cells, and what the anchor check does.** NGFS publishes a price only every five years (2025, 2030, 2035 and so on); the model draws straight lines between these points. Originally the point years were read from the timeline header, so changing "First model year" would have silently relabelled the 2030 price as 2031. Now each point year is a fixed, locked cell on Inputs (the "point year (fixed)" rows, for example Inputs row 131 for Central). It is styled as a constant, not as a blue-on-yellow input, because it is source metadata (the year NGFS published the price), not a lever. The Carbon sheet links to those cells. The anchor check (Carbon D25, D35, D45) reads OK only when three things hold: each anchor year equals the NGFS publication year from the config (the locked reference row just below each check, Carbon D26:J26, D36:J36 and D46:J46), the years rise in order, and the first point year is before the first model year. Otherwise it reads ERROR. So if someone types 2026 over the 2030 point year, the years still rise (2025, 2026, 2035), but the check turns red. If you change First model year to 2027 the paths re-interpolate correctly and the checks stay OK. If you set it to 2025 or earlier, the checks show ERROR, because the rule is strict: the first NGFS point (2025) must come before the first model year, not on it. At exactly 2025 the paths still calculate, since 2025 is itself an NGFS point; before 2025 they also return #N/A, because the model would need a price before the first NGFS point.

## What is an assumption, not data

- **The fleet block** (Baseline rows 55 to 57): the number of vehicles (10) and the distance (25,000 km a year) are analyst assumptions, because Eurostat has no fleet data for a firm this size. The 184.9 g CO2 per km is not an assumption: it is the EEA figure for new vans in 2024 (status Sourced, re-read on 2026-10-20).
- **The flat grid factor and flat residual mix paths.** No official Belgian projection was found, so both are held at their 2024 values (see Notes).
- **The UK heat factor** used as a Belgian proxy for purchased heat (DESNZ).
- **The electric van values** (price premium, electricity use per km, life, charger, maintenance): round figures of the author, because no citable value was found.
- **The RVO price year**, assumed to be the list year.
- **No size or illiquidity premium** on the discount rate.

## Likely reviewer questions

1. **Why value added, not turnover, to scale the sector?** Value added measures real activity and is less distorted by pass-through of raw material costs. Turnover is shown as a memo (D19) and gives a ratio about 39% higher; both are visible.
2. **What is NCV versus GCV, and why does it matter?** GCV counts the heat from condensing flue-gas water vapour, NCV does not. Eurostat uses NCV, gas prices use GCV. I convert with a ratio of 1.108 from DESNZ factors so energy and price are consistent.
3. **Your bottom-up emissions are lower than the Eurostat accounts. Why?** The accounts include process emissions and other gases from large chemical plants. Combustion is 68% of the scaled figure, and I do not force a reconciliation.
4. **Why are location-based and market-based Scope 2 never added?** They describe the same electricity with different factors. Adding them double counts. The GHG Protocol requires dual reporting, not summing.
5. **Why is the discount rate real?** The cash flows are in constant 2025 euros, so discounting at a nominal rate would be inconsistent and would penalise long-lived projects. Fisher converts the nominal 7.811% to 6.22% at 1.5% inflation.
6. **Why take out 1.5% inflation rather than recent inflation?** Damodaran's euro cost of capital already contains 1.5% expected euro inflation. To make the rate real, exactly that inflation has to come out. Recent euro-area inflation (3.8% in September 2026, Rates D28) is shown as context only; the discount-rate driver of the tornado moves the real rate by plus or minus 2 points.
7. **What are the NGFS carbon prices, and can you rely on them?** They are model shadow prices, the cost of the last tonne abated in the model, from NGFS Phase V (REMIND-MAgPIE, region EU 28). They are scenario inputs, not forecasts. The price cross-check on Notes shows how much lower the result is with two other models and with official EU price assumptions.
8. **How did you convert US dollars from 2010 into euros from 2025?** Divide by the 2010 average exchange rate of 1.3257 US dollars per euro, then multiply by euro-area HICP 2025 over 2010. The factor is 1.0427. The weak point is the assumption that the dollar held its 2010 real value; the route through US consumer prices gives about 1.31.
9. **Why does the Central scenario sit above today's EUA price, and the Low scenario far below it?** The EUA 2025 average is EUR 73.43. The Central 2025 NGFS value is EUR 120.82, so Central is above the market (gap -47.39), and High (159.74) is further above (gap -86.31). Only Low (29.20) is below the market, by about 44 euros. The NGFS values are model shadow prices, not market quotes. The Exposure sheet bridges the short run: it starts at the market price and reaches the scenario in 2030.
10. **How do you know the formulas are right?** The values stored in the file come from a separate Python reference model, not from the workbook formulas. A test then calculates every formula in the workbook from its inputs with a small evaluator and compares the two, so a wrong cell reference would be caught. Where Excel and Python behave differently (text in arithmetic, a whole range used as one number, chained comparisons such as a<b<c), the evaluator refuses with an error instead of guessing. Other tests change First model year and the point years and check that the anchor check turns to ERROR when it should. Versions up to 1.0.1 were also recalculated in Excel desktop; version 1.1.0 has not been yet (docs/EXCEL_CHECKS.md).
11. **What is ETS2, and when does it start?** A second EU carbon market for fuels used in buildings, road transport and industry outside ETS1. Fuel suppliers have to surrender the allowances. The start was postponed to 2028 by Regulation (EU) 2026/667 (Carbon D55). Natural gas, LPG and road diesel are in scope; electricity and heat are not.

## What comes next

[03-measures-macc.md](03-measures-macc.md) explains the six measures: cash flows, NPV, IRR, payback, abatement cost and the cost curve. [04-carbon-exposure-sensitivity.md](04-carbon-exposure-sensitivity.md) applies the three carbon price paths, with and without acting, and tests what moves the result.
