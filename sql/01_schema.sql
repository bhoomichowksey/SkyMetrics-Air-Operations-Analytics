/* ============================================================
   Air Operations Analytics Dashboard
   01_schema.sql — Core tables (single source of truth)
   Target: SQL Server / Azure SQL / PostgreSQL (minor syntax
   differences noted inline)
   ============================================================ */

DROP TABLE IF EXISTS fact_flights;
DROP TABLE IF EXISTS dim_airline;
DROP TABLE IF EXISTS dim_airport;
DROP TABLE IF EXISTS dim_gate;
DROP TABLE IF EXISTS dim_aircraft;
DROP TABLE IF EXISTS dim_date;

-- ---------------------------------------------------------
-- Dimension: Date
-- ---------------------------------------------------------
CREATE TABLE dim_date (
    date_key        DATE PRIMARY KEY,
    day_name        VARCHAR(10),
    day_num         INT,
    week_num        INT,
    month_num       INT,
    month_name      VARCHAR(10),
    quarter_num     INT,
    year_num        INT,
    is_weekend      BIT
);

-- ---------------------------------------------------------
-- Dimension: Airline
-- ---------------------------------------------------------
CREATE TABLE dim_airline (
    airline_id      INT IDENTITY(1,1) PRIMARY KEY,
    airline_name    VARCHAR(100) NOT NULL
);

-- ---------------------------------------------------------
-- Dimension: Airport (origin / destination lookups)
-- ---------------------------------------------------------
CREATE TABLE dim_airport (
    airport_code    VARCHAR(5) PRIMARY KEY,
    airport_name    VARCHAR(100),
    city            VARCHAR(100),
    region          VARCHAR(50)
);

-- ---------------------------------------------------------
-- Dimension: Gate
-- ---------------------------------------------------------
CREATE TABLE dim_gate (
    gate_id         VARCHAR(10) PRIMARY KEY,
    terminal        VARCHAR(5),
    gate_type       VARCHAR(20)   -- Domestic / International / Regional
);

-- ---------------------------------------------------------
-- Dimension: Aircraft type
-- ---------------------------------------------------------
CREATE TABLE dim_aircraft (
    aircraft_type   VARCHAR(20) PRIMARY KEY,
    manufacturer    VARCHAR(50),
    seat_capacity   INT,
    body_type       VARCHAR(20)   -- Narrow-body / Wide-body / Regional Jet
);

-- ---------------------------------------------------------
-- Fact: Flights (one row per flight leg)
-- ---------------------------------------------------------
CREATE TABLE fact_flights (
    flight_id               VARCHAR(15) PRIMARY KEY,
    flight_date              DATE NOT NULL REFERENCES dim_date(date_key),
    airline                  VARCHAR(100),
    flight_number             VARCHAR(10),
    aircraft_type             VARCHAR(20) REFERENCES dim_aircraft(aircraft_type),
    origin                    VARCHAR(5)  REFERENCES dim_airport(airport_code),
    destination                VARCHAR(5) REFERENCES dim_airport(airport_code),
    gate                      VARCHAR(10) REFERENCES dim_gate(gate_id),
    scheduled_departure        DATETIME,
    actual_departure            DATETIME,
    scheduled_arrival           DATETIME,
    actual_arrival               DATETIME,
    departure_delay_min          DECIMAL(10,2),
    arrival_delay_min             DECIMAL(10,2),
    delay_cause                   VARCHAR(50),
    status                         VARCHAR(20),   -- Completed / Cancelled / Diverted
    distance_miles                  INT,
    passengers                       INT,
    gate_turnaround_min                DECIMAL(10,2),
    on_time_flag                        BIT
);

CREATE INDEX ix_fact_flights_date ON fact_flights(flight_date);
CREATE INDEX ix_fact_flights_airline ON fact_flights(airline);
CREATE INDEX ix_fact_flights_gate ON fact_flights(gate);
CREATE INDEX ix_fact_flights_origin ON fact_flights(origin);
