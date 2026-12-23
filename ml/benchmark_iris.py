"""20 latences réseau de bout en bout par configuration du serveur local."""
import argparse
import csv
import statistics
import sys
from time import perf_counter

import requests

parser = argparse.ArgumentParser()
parser.add_argument("port", type=int)
args = parser.parse_args()
url = f"http://127.0.0.1:{args.port}/classify"
body = {"measurements": [5.1, 3.5, 1.4, 0.2]}
session = requests.Session()
session.post(url, json=body, timeout=5).raise_for_status()
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["essai", "latency_ms", "label", "tokens"])
times = []
for trial in range(1, 21):
    start = perf_counter()
    response = session.post(url, json=body, timeout=5)
    elapsed = (perf_counter() - start) * 1000
    response.raise_for_status()
    prediction = response.json()
    assert prediction["label"] == "setosa"
    assert prediction["tokens"] is None
    times.append(elapsed)
    writer.writerow([trial, round(elapsed, 4), prediction["label"], "N/A"])
print(f"médiane={statistics.median(times):.4f} ms ; p95={sorted(times)[18]:.4f} ms", file=sys.stderr)
