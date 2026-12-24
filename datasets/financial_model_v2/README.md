# AI Marketing & Sales Hub — Financial Model V2

**Status: synthetic model only.** Planning horizon: 1 January–31 March 2027 (90 days). A separate demonstration scope for a fictional mobile operator, not an Alpha-Mobile budget, actual forecast, or verified company economics. Currency RUB. No campaign launch, external publication, CRM action or budget change is authorized.

## 1. Source hierarchy and compatibility

- `datasets/baseline/` and `datasets/live_update/` remain the sole sources of historical synthetic records. Use full original files for historical analysis, not the new model. Inventory supplied 23 CSV descriptions, row counts and at most five sample rows; only the five-row December channel budget was fully visible. Other historic totals are not inferred from samples.
- The full December budget sample totals 290,160.14 RUB. It contains search, social, affiliate, bank_app and organic. The model uses three times each December reported amount, rounded by channel, for a planning reference of 870,480 RUB. December is not necessarily closed or mature; this is a normalized assumption, not a run-rate forecast. `digital` includes both paid and owned/organic acquisition-channel costs in this particular ledger; it is not exclusively paid media.
- 600 LIVE lead rows and 75 LIVE customer rows establish a scale, not verified attribution or completed 14-day cohorts. For planning use 1,800 leads and 225 channel activations, with **assumed** distribution across five channels. A further 18 baseline reactivations from a separate model cohort of 300 prior leads are included in the portfolio, hence 243 total baseline activations. Do not overwrite historical cohort numbers.
- Existing MAIN summary: 162 tasks, 666 h AS IS, 508 h internal TO BE, rate 1,200 RUB/h. Full 15-row model was not supplied; verify locally. Model assumes an allocated cash FOT envelope of 799,200 RUB remains constant. This is not proof of real salary cost. Newly insourced output and lifecycle actions consume some released capacity; `workload_capacity.csv` separates these incremental hours. Assumed separate scope and sufficient skills/capacity must be validated. No FOT cash saving.
- V1 (90,000 RUB/month pilot and ARPU 196) is a different illustrative scope. Do not add V1 to V2 or overwrite V1. V2 uses modeled ARPU 650 RUB/month in the range of supplied customer examples (not the full-base mean), and a 58% margin fraction consistent with the sample campaign revenue/margin ratio (not a verified service margin). An assumed 3,000 existing active subscribers are used as a planning cohort; 10,000 baseline rows do not establish that count. Churn 9% per 90 days is an assumption. External benchmarks contextualize the case, not establish any operator's economics.
- Local check `verify_local.py` compares the full historic ledger, campaigns, funnel, leads, customer snapshot and process table. It flags reconciliation gaps, does not modify files, and does not write to the registry. Historical budget and campaign spend may differ: investigate, never add them together. Actual customer IDs, lead linkage, maturity and permissions must be checked in a real pilot.

## 2. Model logic and files

| File | Purpose |
|---|---|
| assumptions.csv | Explicit assumptions and provenance |
| channel_reference.csv | December reference + normalized 90d channel input |
| campaign_budget_response.csv | 3 synthetic scenarios × 5 channels × 9 spend options, diminishing response, modeled marginal CAC/CPL/CR and margin ROMI |
| budget_allocation_scenarios.csv | Selected allocations for two alternative objectives |
| acquisition_strategy_comparison.csv | Cost-preserving-volume vs growth-under-fixed-cap comparison |
| content_production_economics.csv | Research, copy, image/banner, video, landing, deck procurement; vendor unit costs, insourced workload |
| creative_landing_experiments.csv | Independent illustrative test arms; not measured lifts and not additive |
| customer_monetization.csv | Disjoint assumed retention, upsell, cross-sell and prior-lead reactivation cohorts |
| commercial_experiment_examples.csv | Separate MNP, scoring, SEO, pricing, bank ecosystem and retention tests, not included in portfolio |
| commercial_90d.csv | Aggregate activations, modeled revenue and contribution, channel economics |
| subscriber_unit_economics.csv | Simplified steady-state margin LTV, churn and LTV/channel CAC |
| ai_resource_costs.csv | Modeled input/output tokens, embeddings, rerank, image/video, infrastructure and support |
| implementation_costs.csv | One-time integration and training |
| workload_capacity.csv | Gross released internal hours, incremental insourcing/program work, residual hours |
| cost_ledger_90d.csv | 6 original hub_v3 cost groups and stable IDs, no duplicate costs within scenario |
| cost_groups_90d.csv | Grouped costs for Dashboard |
| business_impact_model.csv | Consolidated economics and incremental margin, for Dashboard and reports |
| economics_input_*_90d.json | Complete valid inputs for existing Economics MCP, each an alternative |
| economics_result_*_90d.json | Verified outputs from the supplied hub_v3.calc source snapshot |
| data_map.csv, metric_definitions.csv | Source map, calculations and limitations |
| financial_model.xlsx | Excel review and formula-driven summary |
| financial_model_validation.ipynb, verify_local.py | Local read-only audit and validation in JupyterLab or terminal |

### Acquisition and optimization

Response curves: expected channel activations = rounded reference activations × model uplift × (spend/reference spend)^elasticity (round the final product). Response choices are 60%–140% of reference spend in 10-point increments. Uplifts and exponents are synthetic assumptions, not measured from existing campaigns or an estimated MMM. Exhaustive discrete search minimizes channel costs subject to at least 225 channel activations, or maximizes channel activations within the original channel budget cap. It does not model all possible allocations, auction dynamics, seasonality, lead quality or causal incrementality. Marginal CAC is a finite-difference estimate between adjacent points. The growth-under-cap strategy and cost strategy are mutually exclusive; only the cost strategy is included in the portfolio economics. No real budget changes.

Leads follow the same synthetic concave spend response without treatment uplift; additional uplift is assigned to conversion. Within-period acquisition revenue uses 650 RUB/month × 1.5 billed months. Margin ROMI can remain negative over this short window even if CAC falls. The supplied historic revenue_90d field is a different cohort metric; don't mix it with calendar-period revenue. LTV is a separate simplified steady-state estimate (no discounting), not cash in the 90-day model.

### Commercial and capacity scope

3,000 modeled existing active subscribers partitioned into disjoint retention (800), upsell (1,200) and cross-sell (1,000) cohorts. Baseline churn is 9% with departing users modeled as paying 1.5 months. New channel customers and prior-lead reactivations are separate. Additional retention saves 1.5 months of revenue for each modeled retained user; upsell/cross-sell use net incremental monthly revenue after hypothetical discounts × 1.5 months. All program costs appear once in `other`; their margin contributions are **before** those program costs. This permits net business impact = net cost saving + incremental contribution before marketing, without deducting program costs twice. This is not total corporate profit. Baseline recurring contribution and new customer revenue are assumed rather than actual. Real uplift, contact consent, eligibility and overlap must be verified using experiments and customer-level data. MNP and standalone test examples must not be added to this forecast because their effects may overlap with acquisition/lifecycle uplift.

The 180,000 RUB contractor envelope is modeled external work separate from the allocated FOT. AI production keeps asset counts constant and reduces vendor quantities, subject to human quality review. Image/video generation is a scenario, not confirmation that OpenClaw currently has a functioning media-generation tool. Incremental internal work is modeled separately and deducted from gross released hours. Resource costs are a modeled 30,000 RUB incremental envelope over 90 days; use instead of, not in addition to, legacy per-run estimates. No actual token telemetry or provider invoices were supplied. Implementation is 60,000 RUB of separately incremental cost. Validate whether salaries, infrastructure and support already cover any items before actual costing.

### Financial checks and registry

Use all six existing groups `fot`, `contractors`, `digital`, `other`, `ai`, `implementation`. All before/after values in JSON are non-negative integer RUB for the same 90-day scope. Budget equals total baseline cost; stable cost IDs are unique per scenario. Only MAIN should record the agreed portfolio. `confirmed_goal` remains false for a model; `model_target_reached` is separate conditional arithmetic. ROI and estimated payback use the current hub_v3 formulas (uniform savings, no timing verification). Revenue and margin growth must not be counted toward 20% cash-expense reduction. No separate registry entry per agent or alternative: current V3.2 registry has one slot per start/status, so use **base** as the selected demonstration snapshot if no conflicting record exists; calculate other scenarios without recording. Never overwrite or delete existing registry entries to resolve a conflict.

## 3. Installation and local verification

1. Copy the archive into Downloads; from `~/AI-Marketing-Sales-Hub` run `unzip -n ~/Downloads/financial_model_v2.zip -d datasets/`. The archive creates `datasets/financial_model_v2/`. It doesn't modify existing datasets, code, configuration or registry.
2. Run `.venv/bin/python datasets/financial_model_v2/verify_local.py`, or open `financial_model_validation.ipynb` in JupyterLab. Full-source validation is only possible on the local Mac. The bundled calculations were checked against the uploaded hub_v3 source; exact local compatibility must be verified.
3. Tell MAIN once that V2 is the canonical planned 90-day model, distinct from historical Baseline/LIVE and the separate V1 pilot. It should read this README, `data_map.csv`, and relevant tables via existing file tools and pass the agreed input JSON to Economics MCP. File access for every agent has not been verified; do not assume loading the archive automatically exposes files to the runtime. If specialists cannot read them, MAIN can delegate relevant approved aggregates. No MCP/skill/agent changes required just to install the files.
4. Dashboard/Simulator can read `business_impact_model.csv`, `cost_groups_90d.csv` and `budget_allocation_scenarios.csv`. Existing Dashboard code was not supplied; this archive provides compatible data tables, not a verified Dashboard UI integration. No need to index numeric CSV tables in RAG; use RAG for methodology and knowledge rather than as the source of numerical truth.

## 4. Methodological references

- Google Meridian, response curves and budget optimization: https://developers.google.com/meridian/docs/post-modeling/interpret-optimizations — methodological reference for diminishing returns and constrained budget allocation, not source of synthetic elasticity/uplift values.
- ComNews Research, Russian MVNO market (2025 results): https://www.comnews.ru/content/245711/2026-06-08/2026-w24/1007/kolichestvo-abonentov-virtualnykh-operatorov-mobilnoy-svyazi-2025-g-vyroslo — sector context; not an Alpha-Mobile financial disclosure.
- hh.ru, marketing occupation and market trends: https://hh.ru/blog/marketer — labor market context only. The 1,200 RUB/hour rate comes from the project's existing synthetic model, not this survey.

All numeric effects in this archive are generated scenario assumptions. No metric is adjusted to meet 20%, no factual AI effect is claimed, and commercial performance needs a real controlled pilot.
