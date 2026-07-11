# ✈️ Air Operations Analytics Dashboard | Power BI · SQL · Python · EDA

Multi-page Power BI dashboards built for **Air Operations leadership use
cases** — on-time performance KPIs, delay root-cause breakdowns, and gate
utilization trends — with curated SQL views as the single source of truth
for consistent metrics across front-line management, eTeam reporting, and
ad-hoc decision support.

---

## 🚀 Live Dashboard

> Add your deployed Streamlit link here after deploying (see
> `docs/Deployment_Guide.md`):
> `[Click here to view the live dashboard](YOUR-STREAMLIT-APP-URL-HERE)`

A Power BI (`.pbix`) version is also supported — see `powerbi/Build_Guide.md`
if you prefer that route instead of / in addition to the Streamlit app.

---

## 📈 Key Metrics (computed from the dataset)

| Metric | Value |
|---|---|
| Total flights | 60,000 |
| Completed flights | 57,916 |
| Cancelled flights | 1,807 (3.0%) |
| Diverted flights | 277 |
| On-time performance | 82.2% |
| Avg arrival delay | 7.0 min |
| Avg departure delay | 10.1 min |
| Avg gate turnaround | 41.5 min |
| Total passengers | 8,345,876 |
| Top delay cause | Weather |
| Gates tracked | 60 |
| Airlines tracked | 6 |
| Distinct routes | 210 |

---

## 📌 Project Overview

Air operations teams manage thousands of daily flight legs across gates,
routes, and crews. This project turns raw flight-level operational data
into **leadership-ready insights** — on-time performance, delay drivers,
and gate throughput — using SQL for data modeling and Power BI for
visualization, backed by a Python EDA layer for validation.

---

## 🎯 Business Objectives

- Monitor system-wide on-time performance (OTP) KPIs
- Identify and quantify root causes of delay (weather, ATC, crew, maintenance, etc.)
- Track gate utilization and turnaround efficiency
- Provide a single, consistent metric layer for front-line ops, eTeam
  reporting, and ad-hoc leadership questions
- Support data-driven decisions on scheduling, staffing, and gate assignment

---

## 📂 Dataset Overview

Synthetic flight-leg dataset (`data/air_operations.csv`, 60,000 rows) generated
by `data/generate_data.py`, including:

- Flight identifiers (ID, airline, flight number, aircraft type)
- Origin / destination / assigned gate
- Scheduled vs. actual departure and arrival timestamps
- Departure and arrival delay minutes
- Delay root cause (Weather, ATC, Crew, Maintenance, Late Inbound Aircraft, Security, Gate Congestion)
- Flight status (Completed / Cancelled / Diverted)
- Distance, passenger count, gate turnaround minutes, on-time flag

Data is analyzed at **daily, monthly, and quarterly** granularity.

> Swap in real operational data by matching this same column structure —
> the SQL views and DAX measures will work unchanged.

---

## 🧱 Project Architecture

```
air-ops-dashboard/
├── data/
│   ├── generate_data.py        # synthetic dataset generator
│   └── air_operations.csv      # generated dataset (60,000 rows)
├── sql/
│   ├── 01_schema.sql           # star schema: fact_flights + dimensions
│   ├── 02_load_staging.sql     # staging load + dimension population
│   └── 03_views.sql            # curated KPI views (single source of truth)
├── python/
│   └── eda.py                  # EDA: OTP, delay causes, gate util, routes
├── powerbi/
│   ├── DAX_Measures.md         # all DAX measures used in the dashboard
│   └── Build_Guide.md          # step-by-step .pbix build instructions
├── docs/
│   └── Deployment_Guide.md     # where/how to publish the live dashboard
├── images/                     # dashboard page screenshots (add after building)
├── app.py                      # Streamlit dashboard (deployable, cross-platform)
├── .streamlit/config.toml      # dashboard theme
└── README.md
```

The dashboard itself is structured into **five analytical pages**, matching
enterprise ops-dashboard conventions:

1. Home / Landing
2. Operations Overview
3. On-Time Performance
4. Delay Root-Cause
5. Gate Utilization
6. Route / Network

---

## 📊 Page-wise Business Explanation

### 1️⃣ Home / Landing Page
**Purpose:** Introduces the dashboard and provides navigation.
**Business Value:** Stakeholder-ready entry point; improves usability for
leadership reviewing the report cold.

### 2️⃣ Operations Overview
**KPIs:** Total Flights, Completed Flights, Cancellation Rate, On-Time
Performance %, Avg Arrival/Departure Delay.
**Insights:** Monthly/quarterly trend, OTP by airline, top delay causes at a glance.
**Business Value:** Executive-level snapshot for daily/weekly ops reviews.

### 3️⃣ On-Time Performance
**Key Metrics:** OTP % by airline, by route, rolling 7-day OTP, day-of-week
and hour-of-day heatmap.
**Business Value:** Pinpoints where and when performance degrades to
target interventions.

### 4️⃣ Delay Root-Cause
**Key Analysis:** Delay events and average delay minutes by cause
(Weather, ATC, Crew, Maintenance, Late Inbound Aircraft, Security, Gate
Congestion), cause trend over time, cause-by-airline matrix.
**Business Value:** Directs root-cause corrective action instead of
treating delay as one undifferentiated number.

### 5️⃣ Gate Utilization
**Key Metrics:** Flights handled per gate, average/min/max turnaround
time, busiest-gate ranking, terminal rollups.
**Business Value:** Informs gate assignment strategy and terminal
congestion management.

### 6️⃣ Route / Network
**Key Insights:** Origin-destination performance table, distance vs.
delay relationship, top routes by volume and by delay exposure.
**Business Value:** Supports network planning and schedule padding decisions.

---

## 🛠 Tools & Technologies Used

- **Microsoft Power BI** (Desktop + Service/Fabric)
- **SQL** (schema design, staging, curated views)
- **Python** — pandas, matplotlib (EDA and validation)
- **DAX** — KPI measures and time intelligence
- Star-schema data modeling
- KPI design & dashboard UX principles

---

## ▶️ How to Use This Repo

1. **Generate the data:**
   ```bash
   cd data
   pip install pandas numpy
   python generate_data.py
   ```
2. **Build the SQL layer** (any SQL Server/Postgres/Azure SQL instance):
   run `sql/01_schema.sql` → `sql/02_load_staging.sql` → `sql/03_views.sql`.
3. **Run the EDA** (optional, for validation/insight-mining before building visuals):
   ```bash
   cd python
   pip install pandas matplotlib
   python eda.py
   ```
4. **Build the Power BI report:** follow `powerbi/Build_Guide.md` and
   `powerbi/DAX_Measures.md`.
5. **Publish:** follow `docs/Deployment_Guide.md` to get a live shareable link.

---

## 📈 Business Impact

This dashboard enables Air Operations stakeholders to:

- Track on-time performance in near real time
- Quantify and prioritize root causes of delay
- Improve gate assignment and terminal throughput
- Standardize metrics across front-line, eTeam, and leadership reporting
- Make faster, data-driven scheduling and staffing decisions

---

## 📚 Key Learnings

- End-to-end BI development: SQL modeling → DAX → dashboard design
- Translating operational business requirements into a metrics layer
- Root-cause style analysis for delay/performance data
- Data storytelling for operations leadership audiences

---

## 🚀 Future Enhancements

- Real-time/near-real-time data feed integration
- Predictive delay forecasting (weather + schedule features)
- Crew and staffing optimization analytics
- Anomaly detection for irregular operations days

---

## 📎 Note

This project uses a **synthetic dataset** (60,000 flight-leg rows) generated
for learning, portfolio, and demonstration purposes. Swap in real
operational data using the same schema to adapt this for production use.
