"""
eda.py
--------
Exploratory Data Analysis for the Air Operations Analytics
Dashboard project.

Produces console summaries + saved charts (PNG) in ./eda_outputs/
covering: on-time performance, delay root causes, gate
utilization, and route-level trends — mirroring the KPIs built
out in Power BI.

Run:
    python eda.py
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "../data/air_operations.csv"
OUT_DIR = "eda_outputs"
os.makedirs(OUT_DIR, exist_ok=True)


def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=[
        "flight_date", "scheduled_departure", "actual_departure",
        "scheduled_arrival", "actual_arrival"
    ])
    df["month"] = df["flight_date"].dt.to_period("M").astype(str)
    return df


def data_quality_report(df):
    print("=== Data Quality ===")
    print("Rows:", len(df))
    print("\nMissing values:\n", df.isna().sum())
    print("\nStatus breakdown:\n", df["status"].value_counts())


def on_time_performance(df):
    print("\n=== On-Time Performance (OTP) ===")
    completed = df[df["status"] == "Completed"]
    otp = completed.groupby("month")["on_time_flag"].mean().mul(100).round(2)
    print(otp)

    ax = otp.plot(kind="line", marker="o", title="Monthly On-Time Performance (%)")
    ax.set_ylabel("OTP %")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/otp_trend.png")
    plt.close()

    airline_otp = completed.groupby("airline")["on_time_flag"].mean().mul(100).round(2).sort_values()
    ax = airline_otp.plot(kind="barh", title="OTP % by Airline")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/otp_by_airline.png")
    plt.close()


def delay_root_cause(df):
    print("\n=== Delay Root-Cause Breakdown ===")
    delayed = df[df["delay_cause"] != "None"]
    cause_counts = delayed["delay_cause"].value_counts()
    print(cause_counts)

    ax = cause_counts.plot(kind="bar", title="Delay Events by Root Cause")
    ax.set_ylabel("Count")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/delay_root_cause.png")
    plt.close()

    avg_delay_by_cause = delayed.groupby("delay_cause")["departure_delay_min"].mean().sort_values()
    print("\nAvg departure delay (min) by cause:\n", avg_delay_by_cause.round(1))


def gate_utilization(df):
    print("\n=== Gate Utilization ===")
    gate_summary = df.groupby("gate").agg(
        flights_handled=("flight_id", "count"),
        avg_turnaround=("gate_turnaround_min", "mean")
    ).sort_values("flights_handled", ascending=False)
    print(gate_summary.head(10))

    top_gates = gate_summary.head(15)
    ax = top_gates["avg_turnaround"].plot(kind="bar", title="Avg Gate Turnaround (min) — Top 15 Busiest Gates")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/gate_turnaround.png")
    plt.close()


def route_analysis(df):
    print("\n=== Route Performance ===")
    completed = df[df["status"] == "Completed"]
    route = completed.groupby(["origin", "destination"]).agg(
        flights=("flight_id", "count"),
        avg_arr_delay=("arrival_delay_min", "mean"),
        on_time_rate=("on_time_flag", "mean")
    ).sort_values("flights", ascending=False)
    print(route.head(10))


def correlation_check(df):
    print("\n=== Correlation: Departure vs Arrival Delay ===")
    completed = df[df["status"] == "Completed"].dropna(
        subset=["departure_delay_min", "arrival_delay_min"])
    corr = completed["departure_delay_min"].corr(completed["arrival_delay_min"])
    print(f"Pearson correlation: {corr:.3f}")


def main():
    df = load_data()
    data_quality_report(df)
    on_time_performance(df)
    delay_root_cause(df)
    gate_utilization(df)
    route_analysis(df)
    correlation_check(df)
    print(f"\nCharts saved to ./{OUT_DIR}/")


if __name__ == "__main__":
    main()
