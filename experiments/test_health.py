from load_balancer.monitor import check_server

servers = [
    ("127.0.0.1", 5001),
    ("127.0.0.1", 5002),
    ("127.0.0.1", 5003),
    ("127.0.0.1", 5004)
]

print("\nChecking Backend Server Health...\n")

for server in servers:

    status = check_server(server)

    if status:
        print(f"Server {server[1]}: ONLINE")
    else:
        print(f"Server {server[1]}: OFFLINE")
