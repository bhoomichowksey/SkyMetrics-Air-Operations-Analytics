/* ============================================================
   03_views.sql
   Curated views — the single source of truth consumed by
   Power BI, eTeam reporting, and ad-hoc analysis.
   ============================================================ */

-- ---------------------------------------------------------
-- vw_flight_performance
-- Row-level, cleaned view used as the primary Power BI fact
-- ---------------------------------------------------------
CREATE OR ALTER VIEW vw_flight_performance AS
SELECT
    f.flight_id,
    f.flight_date,
    d.day_name,
    d.week_num,
    d.month_name,
    d.quarter_num,
    d.year_num,
    d.is_weekend,
    f.airline,
    f.flight_number,
    f.aircraft_type,
    ac.body_type,
    ac.seat_capacity,
    f.origin,
    f.destination,
    f.gate,
    g.terminal,
    f.scheduled_departure,
    f.actual_departure,
    f.scheduled_arrival,
    f.actual_arrival,
    f.departure_delay_min,
    f.arrival_delay_min,
    f.delay_cause,
    f.status,
    f.distance_miles,
    f.passengers,
    f.gate_turnaround_min,
    f.on_time_flag
FROM fact_flights f
LEFT JOIN dim_date d      ON f.flight_date = d.date_key
LEFT JOIN dim_aircraft ac ON f.aircraft_type = ac.aircraft_type
LEFT JOIN dim_gate g      ON f.gate = g.gate_id;

-- ---------------------------------------------------------
-- vw_otp_summary
-- Daily on-time performance KPIs
-- ---------------------------------------------------------
CREATE OR ALTER VIEW vw_otp_summary AS
SELECT
    flight_date,
    airline,
    COUNT(*)                                        AS total_flights,
    SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END)   AS completed_flights,
    SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END)   AS cancelled_flights,
    SUM(CASE WHEN status = 'Diverted' THEN 1 ELSE 0 END)    AS diverted_flights,
    SUM(on_time_flag)                                AS on_time_flights,
    CAST(SUM(on_time_flag) AS DECIMAL(10,4))
        / NULLIF(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0)
        AS on_time_performance_pct,
    AVG(arrival_delay_min)                           AS avg_arrival_delay_min,
    AVG(departure_delay_min)                         AS avg_departure_delay_min
FROM fact_flights
GROUP BY flight_date, airline;

-- ---------------------------------------------------------
-- vw_delay_root_cause
-- Delay-cause breakdown for root-cause analysis
-- ---------------------------------------------------------
CREATE OR ALTER VIEW vw_delay_root_cause AS
SELECT
    delay_cause,
    airline,
    origin,
    COUNT(*)                          AS delay_events,
    AVG(departure_delay_min)          AS avg_departure_delay_min,
    SUM(departure_delay_min)          AS total_delay_minutes
FROM fact_flights
WHERE delay_cause <> 'None'
GROUP BY delay_cause, airline, origin;

-- ---------------------------------------------------------
-- vw_gate_utilization
-- Gate-level turnaround and throughput trends
-- ---------------------------------------------------------
CREATE OR ALTER VIEW vw_gate_utilization AS
SELECT
    gate,
    flight_date,
    COUNT(*)                     AS flights_handled,
    AVG(gate_turnaround_min)     AS avg_turnaround_min,
    MIN(gate_turnaround_min)     AS min_turnaround_min,
    MAX(gate_turnaround_min)     AS max_turnaround_min
FROM fact_flights
GROUP BY gate, flight_date;

-- ---------------------------------------------------------
-- vw_route_performance
-- Origin-destination pair performance for network analysis
-- ---------------------------------------------------------
CREATE OR ALTER VIEW vw_route_performance AS
SELECT
    origin,
    destination,
    COUNT(*)                                    AS total_flights,
    AVG(distance_miles)                         AS avg_distance_miles,
    AVG(arrival_delay_min)                      AS avg_arrival_delay_min,
    CAST(SUM(on_time_flag) AS DECIMAL(10,4)) / COUNT(*) AS on_time_rate
FROM fact_flights
WHERE status = 'Completed'
GROUP BY origin, destination;
