import socket
import time

from algorithms import select_server, update_ewma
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

# Create load balancer socket
lb = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
lb.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

lb.bind((HOST, PORT))
lb.listen()

print(f"Adaptive Load Balancer running on {HOST}:{PORT}")

try:
    while True:

        client_conn, client_addr = lb.accept()

        print(f"\nClient connected: {client_addr}")

        try:
            request = client_conn.recv(1024)

            if not request:
                continue

            # Check backend server health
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

            # Check whether any server is available
            if not active_servers:
                client_conn.sendall(
                    b"Error: No backend servers available."
                )
                continue

            # Select fastest available server
            backend = select_server(
                active_servers, response_times
            )

            print(f"Selected Server: {backend[1]}")

            start_time = time.perf_counter()

            with socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            ) as server_conn:

                server_conn.settimeout(5)
                server_conn.connect(backend)
                server_conn.sendall(request)

                response = server_conn.recv(1024)

            end_time = time.perf_counter()

            # Calculate response time
            response_time = (
                end_time - start_time
            ) * 1000

            # Update EWMA
            response_times[backend] = update_ewma(
                response_times[backend],
                response_time
            )

            print(f"Response Time: {response_time:.2f} ms")
            print(
                f"EWMA Time: "
                f"{response_times[backend]:.2f} ms"
            )

            client_conn.sendall(response)

        except (ConnectionError, OSError, socket.timeout) as error:
            print(f"Backend connection failed: {error}")
            client_conn.sendall(
                b"Error: Backend server connection failed."
            )

        finally:
            client_conn.close()

except KeyboardInterrupt:
    print("\nAdaptive Load Balancer stopped.")

finally:
    lb.close()

