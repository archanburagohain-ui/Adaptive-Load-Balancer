import csv
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "results"

INPUT_FILE = RESULTS_DIR / "automatic_experiment_results.csv"

# Each trial contains 9 requests
REQUESTS_PER_TRIAL = 9

# Read experimental data
experiments = defaultdict(list)
trial_counts = Counter()
server_counts = defaultdict(Counter)

with open(INPUT_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        algorithm = row["Algorithm"].strip()
        response_time = float(row["Response_Time_ms"])
        status = row["Status"].strip()
        server = row["Server"].strip()

        trial_counts[algorithm] += 1

        trial_number = (
            (trial_counts[algorithm] - 1)
            // REQUESTS_PER_TRIAL
        ) + 1

        experiments[(algorithm, trial_number)].append({
            "response_time": response_time,
            "status": status,
            "server": server
        })

        server_counts[algorithm][server] += 1

# Calculate trial-wise statistics
trial_summary = defaultdict(list)

print("\n========== TRIAL-WISE RESULTS ==========\n")

for (algorithm, trial), records in sorted(experiments.items()):

    times = [r["response_time"] for r in records]
    successes = sum(r["status"] == "Success" for r in records)
    failures = len(records) - successes

    average = statistics.mean(times)

    trial_summary[algorithm].append(average)

    print(
        f"{algorithm} | Trial {trial} | "
        f"Average: {average:.2f} ms | "
        f"Success: {successes} | Failed: {failures}"
    )

# Overall algorithm statistics
print("\n========== OVERALL COMPARISON ==========\n")

overall = {}

for algorithm in sorted(trial_summary):

    records = [
        record
        for (alg, trial), trial_records in experiments.items()
        if alg == algorithm
        for record in trial_records
    ]

    times = [r["response_time"] for r in records]

    successes = sum(r["status"] == "Success" for r in records)
    failures = len(records) - successes

    average = statistics.mean(times)
    std_dev = statistics.pstdev(times)

    overall[algorithm] = {
        "requests": len(records),
        "successes": successes,
        "failures": failures,
        "average": average,
        "std_dev": std_dev
    }

    print(f"Algorithm: {algorithm}")
    print(f"Total Requests: {len(records)}")
    print(f"Successful Requests: {successes}")
    print(f"Failed Requests: {failures}")
    print(f"Average Response Time: {average:.2f} ms")
    print(f"Standard Deviation: {std_dev:.2f} ms")
    print()

# Calculate response-time improvement
if "Round Robin" in overall and "Adaptive" in overall:

    rr = overall["Round Robin"]["average"]
    adaptive = overall["Adaptive"]["average"]

    improvement = ((rr - adaptive) / rr) * 100

    print(
        f"Adaptive response-time improvement: "
        f"{improvement:.2f}%"
    )

# Save trial summary CSV
trial_file = RESULTS_DIR / "trial_summary.csv"

with open(trial_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Algorithm",
        "Trial",
        "Average_Response_Time_ms",
        "Successful_Requests",
        "Failed_Requests"
    ])

    for (algorithm, trial), records in sorted(experiments.items()):

        times = [r["response_time"] for r in records]
        successes = sum(r["status"] == "Success" for r in records)

        writer.writerow([
            algorithm,
            trial,
            round(statistics.mean(times), 2),
            successes,
            len(records) - successes
        ])

# Save overall summary CSV
summary_file = RESULTS_DIR / "algorithm_summary.csv"

with open(summary_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Algorithm",
        "Total_Requests",
        "Successful_Requests",
        "Failed_Requests",
        "Average_Response_Time_ms",
        "Standard_Deviation_ms"
    ])

    for algorithm, values in overall.items():
        writer.writerow([
            algorithm,
            values["requests"],
            values["successes"],
            values["failures"],
            round(values["average"], 2),
            round(values["std_dev"], 2)
        ])

# Graph 1: Overall average response time
algorithms = list(overall.keys())
averages = [overall[a]["average"] for a in algorithms]

plt.figure(figsize=(8, 5))
plt.bar(algorithms, averages)
plt.title("Average Response Time Comparison")
plt.xlabel("Load Balancing Algorithm")
plt.ylabel("Average Response Time (ms)")
plt.tight_layout()
plt.savefig(RESULTS_DIR / "average_response_time_comparison.png")
plt.close()

# Graph 2: Trial-wise average response time
plt.figure(figsize=(8, 5))

for algorithm, values in trial_summary.items():
    plt.plot(
        range(1, len(values) + 1),
        values,
        marker="o",
        label=algorithm
    )

plt.title("Trial-wise Response Time Comparison")
plt.xlabel("Trial Number")
plt.ylabel("Average Response Time (ms)")
plt.xticks(range(1, 6))
plt.legend()
plt.tight_layout()
plt.savefig(RESULTS_DIR / "trial_average_response_time.png")
plt.close()

# Graph 3: Server request distribution
plt.figure(figsize=(8, 5))

servers = ["5001", "5002", "5003"]
x_positions = range(len(servers))
width = 0.35

for index, algorithm in enumerate(algorithms):
    counts = [server_counts[algorithm][s] for s in servers]

    positions = [
        x + (index - (len(algorithms) - 1) / 2) * width
        for x in x_positions
    ]

    plt.bar(positions, counts, width=width, label=algorithm)

plt.title("Backend Server Request Distribution")
plt.xlabel("Backend Server")
plt.ylabel("Number of Requests")
plt.xticks(list(x_positions), servers)
plt.legend()
plt.tight_layout()
plt.savefig(RESULTS_DIR / "server_request_distribution.png")
plt.close()

print("\n========== FILES GENERATED ==========")
print("trial_summary.csv")
print("algorithm_summary.csv")
print("average_response_time_comparison.png")
print("trial_average_response_time.png")
print("server_request_distribution.png")

print("\nAnalysis completed successfully!")
