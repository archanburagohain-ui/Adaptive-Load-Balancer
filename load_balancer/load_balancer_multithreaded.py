import socket
import time
import threading

from algorithms import update_ewma
from monitor import check_server

HOST = "0.0.0.0"
PORT = 8000

# Backend servers
servers = [
    ("10.0.0.3", 5001),
    ("10.0.0.4", 5002),
    ("10.0.0.5", 5003)
]

# Store EWMA response times
response_times = {
    server: None for server in servers
}

# Count requests currently assigned to each server
active_requests = {
    server: 0 for server in servers
}

# Protect shared data
lock = threading.Lock()


def select_best_server(active_servers):
    """
    Select a server using response time
    and its current number of active requests.
    """

    with lock:

        def calculate_score(server):

            # Initial estimate for unmeasured servers
            estimated_time = response_times[server]

            if estimated_time is None:
                estimated_time = 100.0

            # Consider requests already assigned
            return estimated_time * (active_requests[server] + 1)

        return min(active_servers, key=calculate_score)


def handle_client(client_conn, client_addr):

    selected_backend = None

    print(f"\nClient connected: {client_addr}")

    try:
        request = client_conn.recv(1024)

        if not request:
            return

        # Check backend health
        active_servers = [
            server for server in servers
            if check_server(server)
        ]

        print("\nServer Health:")

        for server in servers:
            status = (
                "ONLINE" if server in active_servers
                else "OFFLINE"
            )

            print(f"Server {server[1]}: {status}")

        if not active_servers:
            client_conn.sendall(
                b"Error: No backend servers available."
            )
            return

        # Select and reserve a backend atomically
        with lock:

            selected_backend = min(
                active_servers,
                key=lambda server: (
                    (response_times[server]
                     if response_times[server] is not None
                     else 100.0)
                    * (active_requests[server] + 1)
                )
            )

            active_requests[selected_backend] += 1

        print(f"Selected Server: {selected_backend[1]}")
        print(
            f"Active Requests: "
            f"{active_requests[selected_backend]}"
        )

        start_time = time.perf_counter()

        with socket.socket(
            socket.AF_INET, socket.SOCK_STREAM
        ) as server_conn:

            server_conn.settimeout(5)
            server_conn.connect(selected_backend)
            server_conn.sendall(request)

            response = server_conn.recv(1024)

        end_time = time.perf_counter()

        response_time = (
            end_time - start_time
        ) * 1000

        # Update EWMA
        with lock:

            response_times[selected_backend] = update_ewma(
                response_times[selected_backend],
                response_time
            )

        print(f"Response Time: {response_time:.2f} ms")

        with lock:
            print(
                f"Updated EWMA: "
                f"{response_times[selected_backend]:.2f} ms"
            )

        client_conn.sendall(response)

    except (ConnectionError, OSError, socket.timeout) as error:

        print(f"Request failed: {error}")

        try:
            client_conn.sendall(
                b"Error: Backend server connection failed."
            )
        except OSError:
            pass

    finally:

        # Release backend reservation
        if selected_backend is not None:

            with lock:
                active_requests[selected_backend] -= 1

        client_conn.close()


# Create load balancer
lb = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
lb.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

lb.bind((HOST, PORT))
lb.listen(128)

print(
    f"Load-Aware Adaptive Load Balancer "
    f"running on {HOST}:{PORT}"
)

try:
    while True:

        client_conn, client_addr = lb.accept()

        client_thread = threading.Thread(
            target=handle_client,
            args=(client_conn, client_addr),
            daemon=True
        )

        client_thread.start()

except KeyboardInterrupt:
    print("\nLoad Balancer stopped.")

finally:
    lb.close()

