import socket

HOST = "0.0.0.0"
PORT = 8000

# Backend servers in Mininet
servers = [
    ("10.0.0.3", 5001),
    ("10.0.0.4", 5002),
    ("10.0.0.5", 5003)
]

# Round Robin counter
current_server = 0

# Create Load Balancer socket
lb = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
lb.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

lb.bind((HOST, PORT))
lb.listen()

print(f"Round Robin Load Balancer running on {HOST}:{PORT}")

try:
    while True:

        client_conn, client_addr = lb.accept()

        print(f"\nClient connected: {client_addr}")

        try:
            request = client_conn.recv(1024)

            if not request:
                continue

            # Select server using Round Robin
            backend = servers[current_server]

            current_server = (
                current_server + 1
            ) % len(servers)

            print(f"Selected Server: {backend[1]}")

            # Connect to selected backend
            with socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            ) as server_conn:

                server_conn.settimeout(5)
                server_conn.connect(backend)

                server_conn.sendall(request)

                response = server_conn.recv(1024)

            client_conn.sendall(response)

        except (ConnectionError, OSError, socket.timeout) as error:

            print(f"Backend connection failed: {error}")

            client_conn.sendall(
                b"Error: Backend server connection failed."
            )

        finally:
            client_conn.close()

except KeyboardInterrupt:
    print("\nRound Robin Load Balancer stopped.")

finally:
    lb.close()
