import csv
import os
from datetime import datetime

# Project results directory
RESULTS_DIR = "results"

# Create results directory if it does not exist
os.makedirs(RESULTS_DIR, exist_ok=True)

# CSV file name
filename = os.path.join(
    RESULTS_DIR,
    "load_balancer_results.csv"
)

# Experiment details
algorithm = input("Enter algorithm (Round Robin / Adaptive): ")

total_requests = int(input("Enter total requests: "))

# Store experiment results
results = []

print("\nEnter the result for each request:\n")

for i in range(1, total_requests + 1):

    print(f"Request {i}")

    server = input("Selected server (5001/5002/5003): ")

    response_time = float(
        input("Response time in milliseconds: ")
    )

    status = input("Status (Success/Failed): ")

    results.append([
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        algorithm,
        i,
        server,
        response_time,
        status
    ])

# Check whether CSV file already exists
file_exists = os.path.isfile(filename)

# Save results
with open(filename, "a", newline="") as file:

    writer = csv.writer(file)

    if not file_exists:
        writer.writerow([
            "Timestamp",
            "Algorithm",
            "Request_ID",
            "Server",
            "Response_Time_ms",
            "Status"
        ])

    writer.writerows(results)

print("\nExperiment results saved successfully!")
print("File:", filename)
