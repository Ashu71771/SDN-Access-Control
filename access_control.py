from pox.core import core
import pox.openflow.libopenflow_01 as of

log = core.getLogger()

mac_to_port = {}
ALLOWED_HOSTS = ["10.0.0.1", "10.0.0.2"]

def _handle_PacketIn(event):
    packet = event.parsed
    dpid = event.dpid
    in_port = event.port

    if not packet.parsed:
        return

    mac_to_port.setdefault(dpid, {})
    mac_to_port[dpid][packet.src] = in_port

    ip_packet = packet.find('ipv4')

    # 🔴 ACCESS CONTROL
    if ip_packet:
        src_ip = str(ip_packet.srcip)

        if src_ip not in ALLOWED_HOSTS:
            log.info(f"BLOCKED: {src_ip}")

            # DROP rule
            msg = of.ofp_flow_mod()
            msg.match = of.ofp_match.from_packet(packet)
            event.connection.send(msg)
            return

    # 🟢 LEARNING SWITCH
    if packet.dst in mac_to_port[dpid]:
        out_port = mac_to_port[dpid][packet.dst]
    else:
        out_port = of.OFPP_FLOOD

    # Install flow rule
    msg = of.ofp_flow_mod()
    msg.match = of.ofp_match.from_packet(packet)
    msg.actions.append(of.ofp_action_output(port=out_port))
    event.connection.send(msg)

    # 🔥 IMPORTANT: send packet immediately
    msg = of.ofp_packet_out()
    msg.data = event.ofp
    msg.actions.append(of.ofp_action_output(port=out_port))
    event.connection.send(msg)

def launch():
    core.openflow.addListenerByName("PacketIn", _handle_PacketIn)
    log.info("Access Control + Learning Switch Running")
