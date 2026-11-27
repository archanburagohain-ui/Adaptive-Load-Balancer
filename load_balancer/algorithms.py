# EWMA smoothing factor
ALPHA = 0.3


def update_ewma(old_time, new_time):
    """
    Update the response-time estimate using EWMA.
    """

    if old_time is None:
        return new_time

    updated_time = (
        ALPHA * new_time
        + (1 - ALPHA) * old_time
    )

    return updated_time


def select_server(servers, response_times):
    """
    Select the backend server with the lowest
    measured response time.

    Servers without measurements are selected first.
    """

    # Give unmeasured servers an initial opportunity
    for server in servers:
        if response_times[server] is None:
            return server

    # Select server with the lowest EWMA response time
    best_server = min(
        servers,
        key=lambda server: response_times[server]
    )

    return best_server
