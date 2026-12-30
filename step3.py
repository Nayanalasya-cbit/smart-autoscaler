"""Step 3: use real web traffic and test fairly.

Workflow:  read archive -> pick one app -> save 14 days -> plot -> test on days 11-14
Data: Azure Functions 2019 (CC-BY), Shahrad et al., "Serverless in the Wild",
      USENIX ATC 2020.
"""
import csv
import math
import sys
import tarfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # save the picture without a window
import matplotlib.pyplot as plt
import numpy as np

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "autoscaler-data"
ARCHIVE = DATA / "azure2019.tar.xz"
TRAFFIC = DATA / "traffic.csv"
APP = b"8c2b9304"       # a busy web app, chosen by looking at days 1-10 only

DAY = 1440              # minutes in a day
TRAIN_DAYS = 10         # days 1-10: learn.  days 11-14: test
CAPACITY = 100          # our assumption: one server handles 100 requests/minute
START_DELAY = 2         # minutes a new server needs to start


def prepare():
    """Add up all web (http) requests of our app, for each minute of 14 days."""
    print("Reading the archive once. This takes a minute or so...")
    days = []
    with tarfile.open(ARCHIVE, "r|xz") as archive:
        for member in archive:
            if not member.name.startswith("invocations_per_function"):
                continue
            total = np.zeros(DAY, dtype=int)
            rows = archive.extractfile(member)
            rows.readline()                                    # skip the header
            for row in rows:
                _, app, _, trigger, counts = row.split(b",", 4)
                if trigger == b"http" and app.startswith(APP):
                    total += np.array(counts.split(b","), dtype=int)
            days.append(total)
            print(f"  day {len(days):>2}: {total.sum():>9,} requests")
    with open(TRAFFIC, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["minute", "requests"])
        writer.writerows(enumerate(np.concatenate(days)))


def plot(traffic):
    x = np.arange(len(traffic)) / DAY + 1
    plt.figure(figsize=(12, 4))
    plt.plot(x, traffic, linewidth=0.5)
    plt.axvspan(TRAIN_DAYS + 1, 15, color="orange", alpha=0.2, label="test days")
    plt.xticks(range(1, 16))
    plt.xlabel("Day")
    plt.ylabel("Requests per minute")
    plt.title("Real web traffic over 14 days")
    plt.legend()
    plt.tight_layout()
    plt.savefig("traffic.png", dpi=120)
    plt.close()


# --- Policies: each sees only the past and returns the load to plan for -------
def reactive(past):
    return past[-1]

def yesterday(past):
    """Average load around this time yesterday (11 minutes, less noisy)."""
    target = len(past) - 1 + START_DELAY - DAY
    return past[target - 5: target + 6].mean()

def with_margin(policy, margin):
    return lambda past: policy(past) * (1 + margin)


def simulate(traffic, policy, first_minute):
    overloaded = cost = 0
    for now in range(first_minute, len(traffic)):
        past = traffic[: now - START_DELAY + 1]
        servers = max(1, math.ceil(policy(past) / CAPACITY))
        cost += servers
        overloaded += traffic[now] > servers * CAPACITY
    return overloaded, cost


if __name__ == "__main__":
    if not TRAFFIC.exists():
        prepare()
    traffic = np.loadtxt(TRAFFIC, delimiter=",", skiprows=1, usecols=1)
    plot(traffic)
    print(f"\n{len(traffic) // DAY} days, average {traffic.mean():.0f}, "
          f"maximum {traffic.max():.0f} requests per minute")

    test_start = TRAIN_DAYS * DAY
    minutes = len(traffic) - test_start
    print(f"Testing on days 11-14 ({minutes} minutes)\n")
    print(f"{'policy':<18}{'overloaded min':>15}{'% of time':>11}{'server-minutes':>16}")
    for name, policy in {
        "reactive": reactive,
        "reactive + 20%": with_margin(reactive, 0.2),
        "yesterday": yesterday,
        "yesterday + 20%": with_margin(yesterday, 0.2),
    }.items():
        bad, cost = simulate(traffic, policy, test_start)
        print(f"{name:<18}{bad:>15}{100 * bad / minutes:>10.1f}%{cost:>16}")
    print("\nPicture saved as traffic.png")