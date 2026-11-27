import socket

def check_server(server):
    """
    Check whether a backend server is available.
    """

    try:
        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        sock.settimeout(2)

        sock.connect(server)

        sock.close()

        return True

    except (ConnectionError, OSError, socket.timeout):
        return False
