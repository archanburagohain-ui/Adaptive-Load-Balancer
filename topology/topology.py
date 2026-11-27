from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.link import TCLink
from mininet.log import setLogLevel, info
from mininet.cli import CLI


def create_topology():

    net = Mininet(
        controller=None,
        switch=OVSSwitch,
        link=TCLink
    )

    info("*** Creating hosts\n")

    # Client
    h1 = net.addHost(
        'h1',
        ip='10.0.0.1/24'
    )

    # Load Balancer
    h2 = net.addHost(
        'h2',
        ip='10.0.0.2/24'
    )

    # Backend Servers
    h3 = net.addHost(
        'h3',
        ip='10.0.0.3/24'
    )

    h4 = net.addHost(
        'h4',
        ip='10.0.0.4/24'
    )

    h5 = net.addHost(
        'h5',
        ip='10.0.0.5/24'
    )

    info("*** Creating switch\n")

    s1 = net.addSwitch('s1')

    info("*** Connecting hosts to switch\n")

    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(h3, s1)
    net.addLink(h4, s1)
    net.addLink(h5, s1)

    info("*** Starting network\n")

    net.start()

    info("*** Testing network connectivity\n")

    net.pingAll()

    info("*** Starting Mininet CLI\n")

    CLI(net)

    info("*** Stopping network\n")

    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    create_topology()
