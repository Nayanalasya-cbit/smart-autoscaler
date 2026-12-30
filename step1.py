import math

CAPACITY = 100      # requests/second one server can handle
START_DELAY = 2     # minutes a new server needs to start

traffic = [150, 160, 170, 180, 400, 520, 500, 480, 300, 200, 160, 150]

def servers_needed(load):
    return math.ceil(load / CAPACITY)

overloaded = 0
server_minutes = 0

print("minute  load  servers  status")
for minute, load in enumerate(traffic):
    # The servers running now were ordered START_DELAY minutes ago
    seen = traffic[max(0, minute - START_DELAY)]
    servers = servers_needed(seen)
    ok = load <= servers * CAPACITY

    server_minutes += servers
    if not ok:
        overloaded += 1
    print(f"{minute:>6}  {load:>4}  {servers:>7}  {'ok' if ok else 'OVERLOADED'}")

print("Overloaded minutes:", overloaded)
print("Server-minutes used:", server_minutes)
