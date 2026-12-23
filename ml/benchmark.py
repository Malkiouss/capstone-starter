"""Mesure vingt réponses réelles avec le même prompt."""
import csv
import statistics
import sys

import requests

writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["essai", "latency_s", "tokens"])
times = []
for trial in range(1, 21):
    response = requests.post("http://localhost:8080/ask", params={"prompt": "Bonjour"}, timeout=125)
    response.raise_for_status()
    record = response.json()
    times.append(record["latency_s"])
    writer.writerow([trial, times[-1], record["tokens"]])
print(f"médiane={statistics.median(times):.3f}s p95={sorted(times)[18]:.3f}s", file=sys.stderr)
