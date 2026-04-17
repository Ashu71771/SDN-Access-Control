# SDN-Based Access Control System

## Objective
To allow only authorized hosts to communicate using SDN.

## Tools Used
- Mininet
- POX Controller
- OpenFlow

## Topology
- h1 (10.0.0.1) → Allowed
- h2 (10.0.0.2) → Allowed
- h3 (10.0.0.3) → Blocked

## How to Run

### Start Controller
cd pox
./pox.py openflow.of_01 forwarding.access_control

### Start Mininet
sudo mn --topo single,3 --controller=remote

## Test Cases

### Allowed
h1 ping h2

### Blocked
h3 ping h1

### Throughput
h2 iperf -s &
h1 iperf -c 10.0.0.2

## Output
- Unauthorized hosts blocked
- Flow rules installed dynamically
