"""
generate_data.py
------------------
Generates a synthetic Air Operations dataset for the Air Operations
Analytics Dashboard project (Power BI + SQL + Python EDA).

Produces: air_operations.csv (~60,000 flight-leg records)

Columns:
    flight_id, flight_date, airline, flight_number, aircraft_type,
    origin, destination, gate, scheduled_departure, actual_departure,
    scheduled_arrival, actual_arrival, departure_delay_min,
    arrival_delay_min, delay_cause, status, distance_miles,
    passengers, gate_turnaround_min, on_time_flag

Run:
    python generate_data.py
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_ROWS = 60000

AIRLINES = ["SkyLink Air", "AeroWest", "Continental Wings", "Northern Jet",
            "Pacific Air Group", "Metro Airways"]

AIRPORTS = ["JFK", "ORD", "ATL", "DFW", "DEN", "LAX", "SEA", "MIA",
            "PHX", "BOS", "IAH", "CLT", "MSP", "DTW", "PHL"]

AIRCRAFT = ["A320", "A321", "B737-800", "B737-900", "B787-9",
            "E175", "CRJ-900", "A220-300"]

DELAY_CAUSES = ["None", "Weather", "Air Traffic Control", "Crew",
                "Aircraft Maintenance", "Late Inbound Aircraft",
                "Security", "Gate Congestion"]

GATES = [f"{term}{num}" for term in ["A", "B", "C", "D"] for num in range(1, 16)]

STATUS = ["Completed", "Cancelled", "Diverted"]
STATUS_P = [0.965, 0.03, 0.005]


def random_dates(n, start, end):
    delta = (end - start).days
    return [start + timedelta(days=np.random.randint(0, delta)) for _ in range(n)]


def gen_row(i):
    origin, destination = np.random.choice(AIRPORTS, 2, replace=False)
    flight_date = random_dates(1, datetime(2025, 1, 1), datetime(2025, 12, 31))[0]

    sched_dep_hour = np.random.randint(5, 23)
    sched_dep_min = np.random.choice([0, 10, 15, 20, 30, 40, 45, 50])
    scheduled_departure = flight_date.replace(hour=sched_dep_hour, minute=int(sched_dep_min))

    flight_time_min = int(np.random.normal(150, 60))
    flight_time_min = max(35, flight_time_min)
    scheduled_arrival = scheduled_departure + timedelta(minutes=flight_time_min)

    status = np.random.choice(STATUS, p=STATUS_P)

    # Delay modeling: ~35% of flights have a delay > 0
    is_delayed = np.random.random() < 0.35
    if is_delayed:
        dep_delay = max(0, int(np.random.exponential(28)))
        cause_probs = [0.0, 0.28, 0.22, 0.14, 0.18, 0.12, 0.02, 0.04]
        delay_cause = np.random.choice(DELAY_CAUSES, p=cause_probs)
    else:
        dep_delay = max(0, int(np.random.normal(-2, 5)))
        dep_delay = max(0, dep_delay)
        delay_cause = "None"

    actual_departure = scheduled_departure + timedelta(minutes=int(dep_delay))

    # Arrival delay correlates with departure delay +/- noise, sometimes recovered in air
    recovery = np.random.normal(3, 6)
    arr_delay = max(-15, int(dep_delay - recovery))
    actual_arrival = scheduled_arrival + timedelta(minutes=int(arr_delay))

    if status == "Cancelled":
        actual_departure = pd.NaT
        actual_arrival = pd.NaT
        dep_delay = np.nan
        arr_delay = np.nan
        if delay_cause == "None":
            delay_cause = np.random.choice(
                ["Weather", "Aircraft Maintenance", "Crew", "Air Traffic Control"])

    gate_turn = max(15, int(np.random.normal(42, 12)))
    on_time_flag = 1 if (status == "Completed" and not pd.isna(arr_delay) and arr_delay <= 15) else 0

    return {
        "flight_id": f"FL{100000 + i}",
        "flight_date": flight_date.date(),
        "airline": np.random.choice(AIRLINES),
        "flight_number": f"{np.random.randint(100, 9999)}",
        "aircraft_type": np.random.choice(AIRCRAFT),
        "origin": origin,
        "destination": destination,
        "gate": np.random.choice(GATES),
        "scheduled_departure": scheduled_departure,
        "actual_departure": actual_departure,
        "scheduled_arrival": scheduled_arrival,
        "actual_arrival": actual_arrival,
        "departure_delay_min": dep_delay,
        "arrival_delay_min": arr_delay,
        "delay_cause": delay_cause,
        "status": status,
        "distance_miles": max(150, int(np.random.normal(950, 500))),
        "passengers": int(np.clip(np.random.normal(140, 40), 20, 220)),
        "gate_turnaround_min": gate_turn,
        "on_time_flag": on_time_flag,
    }


def main():
    rows = [gen_row(i) for i in range(N_ROWS)]
    df = pd.DataFrame(rows)
    df.to_csv("air_operations.csv", index=False)
    print(f"Generated {len(df):,} rows -> air_operations.csv")


if __name__ == "__main__":
    main()
