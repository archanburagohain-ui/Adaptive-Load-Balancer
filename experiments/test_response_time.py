import socket
import time

HOST = "127.0.0.1"

servers = [5001, 5002, 5003]

for port in servers:

    print(f"\nTesting Server on port {port}")

    start_time = time.perf_counter()

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, port))

        message = f"Test request for Server {port}"
        client.sendall(message.encode())

        response = client.recv(1024).decode()

        end_time = time.perf_counter()

        response_time = (end_time - start_time) * 1000

        print("Response:", response)
        print(f"Response Time: {response_time:.2f} ms")

    except ConnectionError:
        print("Server connection failed.")

    finally:
        client.close()
