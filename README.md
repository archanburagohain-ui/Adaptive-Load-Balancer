# Smart Adaptive Load Balancer for TCP Servers

## 1. Project Overview

The Smart Adaptive Load Balancer for TCP Servers is a Python-based
project designed to distribute incoming client requests across
multiple backend servers.

The system implements two load balancing algorithms:

- **Round Robin:** Distributes incoming requests sequentially
  across available backend servers.
- **Adaptive Least Response Time:** Selects servers based on
  their measured response times using Exponentially Weighted
  Moving Average (EWMA).

The system also includes server health monitoring, automatic
failure detection, recovery detection, and concurrent request
handling.

The project is implemented using Python TCP sockets and
Mininet for network simulation.

**GitHub Repository:**  
https://github.com/archanburagohain-ui/Adaptive-Load-Balancer

## 2. Objectives

- Implement and compare Round Robin and Adaptive load balancing.
- Measure backend server response times.
- Use EWMA to track changing server performance.
- Detect unavailable backend servers.
- Automatically bypass failed servers.
- Detect recovered servers.
- Evaluate performance under concurrent client requests.
- Study the effect of artificial network delays.

## 3. System Architecture

The project uses a client-server architecture with a separate
load balancer and three backend servers.

### Network Components

| Component | Mininet Host | IP Address | Port |
|---|---|---|---|
| Client | h1 | 10.0.0.1 | Dynamic |
| Load Balancer | h2 | 10.0.0.2 | 8000 |
| Backend Server 1 | h3 | 10.0.0.3 | 5001 |
| Backend Server 2 | h4 | 10.0.0.4 | 5002 |
| Backend Server 3 | h5 | 10.0.0.5 | 5003 |

All five hosts are connected through an Open vSwitch (s1).

### Request Processing

1. The client sends a TCP request to the load balancer.
2. The load balancer checks backend server availability.
3. The selected algorithm chooses an appropriate backend.
4. The request is forwarded to the selected server.
5. The backend processes the request and sends a response.
6. The load balancer forwards the response to the client.
7. The adaptive algorithm updates its response-time estimate.
## 4. Load Balancing Algorithms

### 4.1 Round Robin

Round Robin distributes incoming requests sequentially
among the configured backend servers.

For three backend servers, the request sequence is:

Server 5001 → Server 5002 → Server 5003 → Repeat

This approach provides an equal request distribution
when all servers are available.

### 4.2 Adaptive Least Response Time

The adaptive algorithm selects a backend server based
on its measured response time.

It uses Exponentially Weighted Moving Average (EWMA)
to smooth response-time measurements.

The EWMA formula is:

EWMA_new = (α × Current Response Time)
         + ((1 - α) × Previous EWMA)

The smoothing factor used in this project is:

α = 0.3

The algorithm initially gives unmeasured servers an
opportunity to receive requests.

The multithreaded version also considers active requests
assigned to each server.

Its selection score is:

Selection Score = EWMA × (Active Requests + 1)

The server with the lowest selection score is selected.

### 4.3 Server Health Monitoring

The system checks backend availability using TCP
connection attempts.

- Online servers are eligible for request processing.
- Offline servers are temporarily excluded.
- Recovered servers are automatically included again.

Health checks are performed when client requests arrive.

## 5. Concurrent Request Handling

The improved adaptive load balancer uses Python threading
to handle multiple client connections simultaneously.

Each incoming client connection is processed in a separate
thread.

A shared lock protects response-time estimates and active
request counters to maintain consistency during concurrent
operations.

The load balancer considers both:

- Estimated response time (EWMA).
- Number of active requests assigned to each server.

This helps distribute concurrent requests according to
estimated server load.

## 6. Experimental Setup

The project was evaluated using Mininet with three backend
servers configured with different processing delays.

| Backend Server | Port | Processing Delay |
|---|---|---|
| Server 1 | 5001 | 0.1 seconds |
| Server 2 | 5002 | 0.5 seconds |
| Server 3 | 5003 | 1.0 seconds |

### Experiments Performed

1. Round Robin performance evaluation.
2. Adaptive response-time performance evaluation.
3. Five repeated trials for each algorithm.
4. Backend server failure and recovery testing.
5. Concurrent client testing with five clients.
6. Artificial network-delay testing.
7. Response-time and request-distribution analysis.

### Performance Metrics

- Average response time.
- Successful and failed requests.
- Request distribution across backend servers.
- Total concurrent experiment execution time.

## 7. Experimental Results and Performance Analysis

### 7.1 Round Robin vs Adaptive Algorithm

Five trials were conducted for each algorithm, with
nine requests per trial.

| Metric | Round Robin | Adaptive |
|---|---:|---:|
| Total Requests | 45 | 45 |
| Successful Requests | 45 | 45 |
| Failed Requests | 0 | 0 |
| Average Response Time | 652.07 ms | 320.66 ms |
| Success Rate | 100% | 100% |

The Adaptive algorithm achieved approximately 50.82%
lower average response time than Round Robin.

### 7.2 Server Request Distribution

| Server | Round Robin | Adaptive |
|---|---:|---:|
| Server 5001 | 15 | 35 |
| Server 5002 | 15 | 5 |
| Server 5003 | 15 | 5 |

Round Robin distributed requests equally, while Adaptive
preferred the server with the lowest estimated response time.

### 7.3 Concurrent Client Experiments

Five simultaneous clients were used, with three requests
per client.

| Experiment | Requests | Successful | Failed | Execution Time |
|---|---:|---:|---:|---:|
| Concurrent Trial 1 | 15 | 15 | 0 | 2.12 s |
| Concurrent Trial 2 | 15 | 15 | 0 | 1.52 s |
| Network Delay Trial | 15 | 15 | 0 | 3.17 s |
| Concurrent Trial 4 | 15 | 15 | 0 | 2.13 s |

All four experiments achieved a 100% request success rate.

### 7.4 Artificial Network Delay

An additional 100 ms delay was configured in each direction
on the connection between the load balancer and Server 5001.

The experiment demonstrated that network conditions affect
measured response times and influence adaptive server selection.

All 15 concurrent requests completed successfully during
this experiment.

### 7.5 Result Graphs

The following graphs are generated from the experimental data.

#### Average Response Time Comparison

![Average Response Time Comparison](results/average_response_time_comparison.png)

#### Trial-wise Average Response Time

![Trial-wise Average Response Time](results/trial_average_response_time.png)

#### Server Request Distribution

![Server Request Distribution](results/server_request_distribution.png)

These graphs are stored in the `results` directory.

**Note:** The response-time comparison is based on five
sequential trials per algorithm. Concurrent experiment
execution times are separate measurements and should not
be directly compared with the sequential averages.

## 8. Installation and Execution

### 8.1 Requirements

- Ubuntu 24.04 LTS
- Python 3.12
- Mininet 2.3.0
- Open vSwitch
- Python virtual environment
- Matplotlib

### 8.2 Clone the Repository

Clone the project using the following command:

```bash
git clone https://github.com/archanburagohain-ui/Adaptive-Load-Balancer.git
cd Adaptive-Load-Balancer
```

### 8.3 Create and Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 8.4 Install Required Package

```bash
pip install matplotlib
```

### 8.5 Start Mininet

From the project directory:

```bash
sudo python3 topology/topology.py
```

At the Mininet prompt:

```bash
sh ovs-vsctl set-fail-mode s1 standalone
pingall
```

### 8.6 Start Backend Servers

At the Mininet prompt:

```bash
h3 python3 /home/archan/Adaptive-Load-Balancer/servers/server.py 5001 > /tmp/server5001.log 2>&1 &
h4 python3 /home/archan/Adaptive-Load-Balancer/servers/server.py 5002 > /tmp/server5002.log 2>&1 &
h5 python3 /home/archan/Adaptive-Load-Balancer/servers/server.py 5003 > /tmp/server5003.log 2>&1 &
```

### 8.7 Start the Load Balancer

Only one load balancer should run on port 8000 at a time.

Round Robin:

```bash
h2 python3 -u /home/archan/Adaptive-Load-Balancer/load_balancer/load_balancer_round_robin.py > /tmp/round_robin.log 2>&1 &
```

Adaptive:

```bash
h2 python3 -u /home/archan/Adaptive-Load-Balancer/load_balancer/load_balancer_adaptive.py > /tmp/adaptive.log 2>&1 &
```

Multithreaded Adaptive:

```bash
h2 python3 -u /home/archan/Adaptive-Load-Balancer/load_balancer/load_balancer_multithreaded.py > /tmp/multithreaded.log 2>&1 &
```

### 8.8 Run Client

Round Robin:

```bash
h1 python3 /home/archan/Adaptive-Load-Balancer/client/client.py "Round Robin" 9
```

Adaptive:

```bash
h1 python3 /home/archan/Adaptive-Load-Balancer/client/client.py "Adaptive" 9
```

### 8.9 Run Concurrent Experiment

```bash
h1 python3 /home/archan/Adaptive-Load-Balancer/client/concurrent_client.py
```

### 8.10 Stop Mininet

At the Mininet prompt:

```bash
exit
```

## 9. Project Directory Structure

```text
Adaptive-Load-Balancer/
├── client/
├── experiments/
├── load_balancer/
├── results/
├── results_backup/
├── servers/
├── topology/
├── venv/
└── README.md
```

## 10. Limitations

The current implementation has some limitations:

- Backend servers process requests sequentially, so concurrent
  requests may experience queuing.
- The load balancer checks server availability when requests
  arrive rather than using continuous background monitoring.
- A server failure occurring after the health check may cause
  the current request to fail.
- The Adaptive algorithm depends on measured response times
  and may require additional requests to adjust to changing
  network conditions.
- Experiments were conducted in a simulated Mininet
  environment rather than a production network.

## 11. Future Improvements

The project can be improved in several ways:

- Implement automatic retry and failover when a request fails.
- Introduce continuous background health monitoring.
- Improve load distribution using CPU and memory utilization.
- Add more backend servers and larger client workloads.
- Develop a web-based dashboard for real-time monitoring.
- Evaluate the system under different network conditions.
- Explore more advanced adaptive load balancing algorithms.

## 12. Conclusion

This project implements a Smart Adaptive Load Balancer
for TCP servers using Python sockets and Mininet.

It compares Round Robin and Adaptive Least Response Time
algorithms using experimental measurements.

The experimental results show that the Adaptive algorithm
achieved a lower average response time than Round Robin
under the tested server-delay configuration.

The project also demonstrates server health monitoring,
automatic failure bypass and recovery detection, EWMA-based
response-time estimation, and concurrent client handling.

Overall, the project provides a practical demonstration
of how response-time-aware load balancing can improve
request distribution in a simulated network environment.
