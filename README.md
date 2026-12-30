# Smart Autoscaler

An autoscaler that plans ahead for traffic instead of reacting after servers are
already overloaded. Work in progress: the simulator and simple baselines are
done, and the ML forecast comes next.

## The problem

New servers take time to start. A scaler that only looks at current load is
always late, so users see a slow app during spikes. Keeping extra servers
running avoids this but costs more.

Each method is measured on both sides of that trade-off:

- **Overloaded minutes:** load was higher than the running servers could handle
- **Server-minutes:** total server time used (cost)

## Results so far

Tested on days 11-14 of real web traffic (5,760 minutes):

| Method | Overloaded minutes | Server-minutes |
| --- | --- | --- |
| Reactive | 1,712 | 31,952 |
| Reactive + 20% | 845 | 37,680 |
| Same time yesterday | 1,222 | 33,872 |
| Same time yesterday + 20% | 464 | 39,928 |

![Traffic over 14 days](traffic.png)

These are simulation results. They assume one server handles 100 requests per
minute, and that servers take 2 minutes to start or stop.

## Files

| File | What it does |
| --- | --- |
| `step1.py` | Shows why reactive scaling is late, on 12 minutes of traffic |
| `step2.py` | Compares four methods on one day of made-up traffic |
| `step3.py` | Tests on real traffic, split by time |

## Run it

```
pip install numpy matplotlib
python step1.py
python step2.py
```

For `step3.py`, download the
[Azure Functions 2019 dataset](https://github.com/Azure/AzurePublicDataset/blob/master/AzureFunctionsDataset2019.md)
(about 136 MB) and save it as `azure2019.tar.xz` in a folder named
`autoscaler-data` in your home directory. Then run:

```
python step3.py
```

## Next steps

- [ ] ML forecast using recent traffic and the daily pattern
- [ ] Safety margin that adjusts itself to recent errors
- [ ] Live demo with Docker

## Data credit

Azure Functions 2019 trace, licensed under CC-BY. Shahrad et al., "Serverless
in the Wild", USENIX ATC 2020.
