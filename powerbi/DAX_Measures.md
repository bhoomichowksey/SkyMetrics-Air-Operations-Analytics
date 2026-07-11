# DAX Measures — Air Operations Analytics Dashboard

Paste these into a Power BI **Measures table** (recommended: create a
blank table named `_Measures` to keep them organized).

## Core KPIs

```dax
Total Flights =
COUNTROWS ( fact_flights )

Completed Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[status] = "Completed" )

Cancelled Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[status] = "Cancelled" )

Cancellation Rate =
DIVIDE ( [Cancelled Flights], [Total Flights] )

On-Time Flights =
CALCULATE ( SUM ( fact_flights[on_time_flag] ), fact_flights[status] = "Completed" )

On-Time Performance % =
DIVIDE ( [On-Time Flights], [Completed Flights] )

Avg Arrival Delay (min) =
AVERAGE ( fact_flights[arrival_delay_min] )

Avg Departure Delay (min) =
AVERAGE ( fact_flights[departure_delay_min] )

Total Delay Minutes =
SUM ( fact_flights[departure_delay_min] )
```

## Delay Root-Cause Analysis

```dax
Delayed Flights =
CALCULATE ( COUNTROWS ( fact_flights ), fact_flights[delay_cause] <> "None" )

% of Delays by Cause =
DIVIDE ( [Delayed Flights], CALCULATE ( [Delayed Flights], ALL ( fact_flights[delay_cause] ) ) )

Top Delay Cause =
CALCULATE (
    SELECTEDVALUE ( fact_flights[delay_cause] ),
    TOPN ( 1, VALUES ( fact_flights[delay_cause] ), [Delayed Flights], DESC )
)
```

## Gate Utilization

```dax
Avg Gate Turnaround (min) =
AVERAGE ( fact_flights[gate_turnaround_min] )

Flights per Gate =
DIVIDE ( [Total Flights], DISTINCTCOUNT ( fact_flights[gate] ) )

Gate Utilization Rank =
RANKX ( ALL ( fact_flights[gate] ), CALCULATE ( [Total Flights] ), , DESC )
```

## Time Intelligence

```dax
Flights MoM % Change =
VAR CurrMonth = [Total Flights]
VAR PrevMonth = CALCULATE ( [Total Flights], DATEADD ( dim_date[date_key], -1, MONTH ) )
RETURN DIVIDE ( CurrMonth - PrevMonth, PrevMonth )

OTP Rolling 7-Day =
CALCULATE (
    [On-Time Performance %],
    DATESINPERIOD ( dim_date[date_key], MAX ( dim_date[date_key] ), -7, DAY )
)

YTD Flights =
TOTALYTD ( [Total Flights], dim_date[date_key] )
```

## Passenger / Distance

```dax
Total Passengers =
SUM ( fact_flights[passengers] )

Avg Distance (mi) =
AVERAGE ( fact_flights[distance_miles] )

Load Factor Proxy =
DIVIDE ( SUM ( fact_flights[passengers] ), SUMX ( fact_flights, RELATED ( dim_aircraft[seat_capacity] ) ) )
```

---

### Notes
- Build the star schema in Power BI exactly as defined in `sql/01_schema.sql`:
  `fact_flights` in the center, joined to `dim_date`, `dim_airline` (or use the
  text column directly if you skip a separate airline dimension), `dim_airport`,
  `dim_gate`, and `dim_aircraft`.
- Mark `dim_date[date_key]` as the official **Date Table** (Table tools → Mark as date table).
- All relationships should be one-to-many, single direction, from dimension → fact.
