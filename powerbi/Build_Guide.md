# Power BI Build Guide — Air Operations Analytics Dashboard

Power BI's `.pbix` format is a proprietary binary Power BI Desktop creates
and saves — it can't be generated outside the app. This guide gets you
from zero to a finished `.pbix` in about the same shape as the reference
Uber project (multi-page, KPI-driven, DAX-powered).

## 1. Get the data in
1. Open **Power BI Desktop** → **Get Data** → **Text/CSV** → select `data/air_operations.csv`
   (or, if you loaded the SQL layer, **Get Data → SQL Server** and pull from
   `vw_flight_performance`, `vw_otp_summary`, `vw_delay_root_cause`, `vw_gate_utilization`).
2. In Power Query, confirm types: dates as `Date/DateTime`, delay minutes as
   `Decimal Number`, `on_time_flag` as `Whole Number`.
3. If loading straight from CSV, still build the dimension tables (`dim_date`,
   `dim_aircraft`, `dim_gate`, `dim_airport`) as **Reference** queries so the
   model matches the SQL star schema — this keeps DAX time-intelligence
   functions working correctly.

## 2. Build the data model
- Set relationships: `fact_flights` (many) → `dim_date`, `dim_aircraft`,
  `dim_gate`, `dim_airport` (one), per `sql/01_schema.sql`.
- Mark `dim_date` as the official Date Table.
- Create the `_Measures` table and paste in everything from `DAX_Measures.md`.

## 3. Recommended pages (mirrors the Uber reference project's structure)
1. **Home / Landing** — title, branding, page-navigation buttons.
2. **Operations Overview** — Total Flights, OTP %, Cancellation Rate, Avg
   Arrival Delay, monthly trend line, KPI cards.
3. **On-Time Performance** — OTP % by airline, by route, rolling 7-day OTP,
   OTP heatmap by day-of-week / hour-of-day.
4. **Delay Root-Cause** — bar/treemap of delay causes, avg delay minutes by
   cause, cause trend over time, cause by airline matrix.
5. **Gate Utilization** — flights per gate, avg turnaround time, busiest
   gates ranked, terminal-level rollup.
6. **Route / Network** — origin-destination table, map visual (if lat/long
   added to `dim_airport`), distance vs delay scatter.

## 4. Visualization tips
- Use KPI cards + a single accent color for on-time vs delayed states
  (e.g., green/amber/red) — consistent with operations-dashboard conventions.
- Add slicers for `flight_date`, `airline`, `origin`, `delay_cause`.
- Use bookmarks + buttons for page navigation (same pattern as the Uber
  reference dashboard's Home page).
- Add tooltips pages for drill-through on individual flights/gates.

## 5. Save
File → Save As → `AirOps.pbix`. Place it at the repo root next to `README.md`
(matching the reference project's `Uber.pbix` placement).

## 6. Publish
See `docs/Deployment_Guide.md` for publishing to Power BI Service / Fabric
and generating a shareable "Live Dashboard" link.
