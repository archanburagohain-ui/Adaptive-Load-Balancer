import socket
import time
import threading
import csv
from datetime import datetime
from pathlib import Path

HOST = "10.0.0.2"
PORT = 8000

TOTAL_CLIENTS = 5
REQUESTS_PER_CLIENT = 3

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_FILE = PROJECT_DIR / "results" / "concurrent_results.csv"

results = []
lock = threading.Lock()


def send_requests(client_id):

    for request_id in range(1, REQUESTS_PER_CLIENT + 1):

        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(10)

        start_time = time.perf_counter()

        try:
            client.connect((HOST, PORT))

            message = f"Client {client_id}, Request {request_id}"
            client.sendall(message.encode())

            response = client.recv(1024).decode()

            response_time = (
                time.perf_counter() - start_time
            ) * 1000

            status = "Success"
            print(
                f"Client {client_id} | Request {request_id} | "
                f"{response} | {response_time:.2f} ms"
            )

        except (ConnectionError, OSError, socket.timeout) as error:

            response_time = (
                time.perf_counter() - start_time
            ) * 1000

            response = str(error)
            status = "Failed"

            print(f"Client {client_id} | Request {request_id} | Failed")

        finally:
            client.close()

        with lock:
            results.append([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                client_id,
                request_id,
                response,
                round(response_time, 2),
                status
            ])


threads = []

print("\nStarting Concurrent Client Experiment...\n")

experiment_start = time.perf_counter()

for client_id in range(1, TOTAL_CLIENTS + 1):

    thread = threading.Thread(
        target=send_requests,
        args=(client_id,)
    )

    threads.append(thread)
    thread.start()

for thread in threads:
    thread.join()

total_time = time.perf_counter() - experiment_start

RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(RESULTS_FILE, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Timestamp",
        "Client_ID",
        "Request_ID",
        "Response",
        "Response_Time_ms",
        "Status"
    ])

    writer.writerows(results)

successful = sum(1 for row in results if row[5] == "Success")
failed = len(results) - successful

print("\nExperiment Completed!")
print(f"Total Clients: {TOTAL_CLIENTS}")
print(f"Total Requests: {len(results)}")
print(f"Successful: {successful}")
print(f"Failed: {failed}")
print(f"Total Execution Time: {total_time:.2f} seconds")
print(f"Results saved to: {RESULTS_FILE}")
