"""Step 2: compare four ways of scaling on one day of made-up traffic.

Workflow every minute:  look at past load -> plan for a load -> order servers
Servers ordered now are ready START_DELAY minutes later.
"""
import math
import random

CAPACITY = 100      # requests/second one server can handle
START_DELAY = 2     # minutes a new server needs to start


def make_traffic(seed=1):
    """One day (1440 minutes): quiet night, busy evening, noise, 3 sudden spikes."""
    rng = random.Random(seed)
    spikes = {600: 300, 840: 250, 1200: 400}      # start minute: extra load
    traffic = []
    for minute in range(1440):
        daily = 400 - 250 * math.cos(2 * math.pi * (minute - 240) / 1440)
        extra = sum(size for start, size in spikes.items()
                    if start <= minute < start + 20)
        traffic.append(max(0, daily + extra + rng.gauss(0, 20)))
    return traffic


# --- Four policies. Each sees only the past and returns the load to plan for ---
def reactive(past):
    return past[-1]

def reactive_margin(past):
    return past[-1] * 1.20

def forecast(past):
    """Follow the recent trend forward to when the servers will be ready."""
    if len(past) < 6:
        return past[-1]
    slope = (past[-1] - past[-6]) / 5
    return past[-1] + slope * START_DELAY

def forecast_margin(past):
    return forecast(past) * 1.20


def simulate(traffic, policy):
    overloaded = server_minutes = 0
    for now in range(START_DELAY, len(traffic)):
        past = traffic[: now - START_DELAY + 1]   # known when we ordered
        servers = max(1, math.ceil(policy(past) / CAPACITY))
        server_minutes += servers
        overloaded += traffic[now] > servers * CAPACITY
    return overloaded, server_minutes


if __name__ == "__main__":
    traffic = make_traffic()
    print(f"{'policy':<18}{'overloaded min':>15}{'server-minutes':>16}")
    for policy in (reactive, reactive_margin, forecast, forecast_margin):
        overloaded, cost = simulate(traffic, policy)
        print(f"{policy.__name__:<18}{overloaded:>15}{cost:>16}")
