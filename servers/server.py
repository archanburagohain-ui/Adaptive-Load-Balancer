import socket
import sys
import time

HOST = "0.0.0.0"

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5001

# Different processing delays for each server
if PORT == 5001:
    DELAY = 0.1
elif PORT == 5002:
    DELAY = 0.5
elif PORT == 5003:
    DELAY = 1.0
else:
    DELAY = 0.1

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind((HOST, PORT))
server.listen()

print(f"Server running on port {PORT}")
print(f"Processing delay: {DELAY} seconds")

try:
    while True:
        conn, addr = server.accept()

        try:
            data = conn.recv(1024).decode()

            if not data:
                continue

            print(f"Received: {data}")

            # Simulate server processing workload
            time.sleep(DELAY)

            response = (
                f"Response from Server {PORT} "
                f"(Delay: {DELAY} seconds)"
            )
            conn.sendall(response.encode())

        finally:
            conn.close()

except KeyboardInterrupt:
    print(f"\nServer {PORT} stopped.")

finally:
    server.close()
