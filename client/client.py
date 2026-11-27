import socket
import time
import csv
import sys
import re
from datetime import datetime
from pathlib import Path

HOST = "10.0.0.2"
PORT = 8000

# Experiment configuration
ALGORITHM = sys.argv[1] if len(sys.argv) > 1 else "Unknown"
TOTAL_REQUESTS = int(sys.argv[2]) if len(sys.argv) > 2 else 9

# CSV output location
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_FILE = PROJECT_DIR / "results" / "automatic_experiment_results.csv"

# Store experiment results
results = []

for i in range(1, TOTAL_REQUESTS + 1):

    print(f"\nSending Request {i}...")

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(5)

    start_time = time.perf_counter()

    server_id = "Unknown"
    status = "Failed"

    try:
        client.connect((HOST, PORT))

        message = f"Hello! This is Client Request {i}."
        client.sendall(message.encode())

        response = client.recv(1024).decode()

        end_time = time.perf_counter()

        response_time = (end_time - start_time) * 1000

        print("Received:", response)

        match = re.search(r"Server (\d+)", response)

        if match:
            server_id = match.group(1)

        if server_id != "Unknown" and not response.startswith("Error:"):
            status = "Success"

        print(f"Server: {server_id}")
        print(f"Response Time: {response_time:.2f} ms")
        print(f"Status: {status}")

    except (ConnectionError, OSError, socket.timeout) as error:

        end_time = time.perf_counter()
        response_time = (end_time - start_time) * 1000

        print("Request failed:", error)

    finally:
        client.close()

    results.append([
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ALGORITHM,
        i,
        server_id,
        round(response_time, 2),
        status
    ])

    time.sleep(0.5)

# Save results to CSV
file_exists = RESULTS_FILE.exists()

with open(RESULTS_FILE, "a", newline="") as file:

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

print("\nExperiment completed!")
print(f"Results saved to: {RESULTS_FILE}")

