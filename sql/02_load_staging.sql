/* ============================================================
   02_load_staging.sql
   Loads air_operations.csv into a staging table, then
   populates dimension and fact tables.
   Adjust BULK INSERT / COPY syntax to your SQL engine.
   ============================================================ */

-- ---------------------------------------------------------
-- Staging table mirrors the raw CSV structure
-- ---------------------------------------------------------
DROP TABLE IF EXISTS stg_air_operations;

CREATE TABLE stg_air_operations (
    flight_id               VARCHAR(15),
    flight_date               DATE,
    airline                    VARCHAR(100),
    flight_number                VARCHAR(10),
    aircraft_type                 VARCHAR(20),
    origin                          VARCHAR(5),
    destination                       VARCHAR(5),
    gate                                VARCHAR(10),
    scheduled_departure                   DATETIME,
    actual_departure                        DATETIME,
    scheduled_arrival                         DATETIME,
    actual_arrival                              DATETIME,
    departure_delay_min                          DECIMAL(10,2),
    arrival_delay_min                              DECIMAL(10,2),
    delay_cause                                     VARCHAR(50),
    status                                            VARCHAR(20),
    distance_miles                                      INT,
    passengers                                           INT,
    gate_turnaround_min                                    DECIMAL(10,2),
    on_time_flag                                             BIT
);

-- SQL Server example:
-- BULK INSERT stg_air_operations
-- FROM 'C:\data\air_operations.csv'
-- WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '\n');

-- PostgreSQL example:
-- COPY stg_air_operations FROM '/data/air_operations.csv'
-- WITH (FORMAT csv, HEADER true);

-- ---------------------------------------------------------
-- Populate dim_date from the distinct dates present
-- ---------------------------------------------------------
INSERT INTO dim_date (date_key, day_name, day_num, week_num, month_num,
                       month_name, quarter_num, year_num, is_weekend)
SELECT DISTINCT
    flight_date,
    DATENAME(WEEKDAY, flight_date),
    DATEPART(DAY, flight_date),
    DATEPART(WEEK, flight_date),
    DATEPART(MONTH, flight_date),
    DATENAME(MONTH, flight_date),
    DATEPART(QUARTER, flight_date),
    DATEPART(YEAR, flight_date),
    CASE WHEN DATEPART(WEEKDAY, flight_date) IN (1,7) THEN 1 ELSE 0 END
FROM stg_air_operations;

-- ---------------------------------------------------------
-- Populate dim_aircraft (static reference — edit as needed)
-- ---------------------------------------------------------
INSERT INTO dim_aircraft (aircraft_type, manufacturer, seat_capacity, body_type)
VALUES
 ('A320',      'Airbus',   180, 'Narrow-body'),
 ('A321',      'Airbus',   220, 'Narrow-body'),
 ('B737-800',  'Boeing',   189, 'Narrow-body'),
 ('B737-900',  'Boeing',   215, 'Narrow-body'),
 ('B787-9',    'Boeing',   290, 'Wide-body'),
 ('E175',      'Embraer',   76, 'Regional Jet'),
 ('CRJ-900',   'Bombardier',90, 'Regional Jet'),
 ('A220-300',  'Airbus',   140, 'Narrow-body');

-- ---------------------------------------------------------
-- Populate dim_gate from distinct gates
-- ---------------------------------------------------------
INSERT INTO dim_gate (gate_id, terminal, gate_type)
SELECT DISTINCT
    gate,
    LEFT(gate, 1),
    'Domestic'
FROM stg_air_operations;

-- ---------------------------------------------------------
-- Populate dim_airport from distinct origin/destination codes
-- ---------------------------------------------------------
INSERT INTO dim_airport (airport_code, airport_name, city, region)
SELECT DISTINCT code, code, code, 'TBD'
FROM (
    SELECT origin AS code FROM stg_air_operations
    UNION
    SELECT destination AS code FROM stg_air_operations
) a;

-- ---------------------------------------------------------
-- Populate fact_flights
-- ---------------------------------------------------------
INSERT INTO fact_flights
SELECT * FROM stg_air_operations;
