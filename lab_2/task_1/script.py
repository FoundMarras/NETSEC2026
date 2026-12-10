from scapy.all import *
from scapy.layers.http import * 

#SYN fingerprint: TTL, window size, MSS, WScale, and the order of the TCP options
def signature(p):
    p_dict = dict(p[TCP].options)
    return (p[IP].ttl,p[TCP].window,p_dict.get("MSS"),p_dict.get("WScale"),[name for name,value in p[TCP].options])

#read the packets from the pcap file
pcap = sniff(offline = "capture-8.pcap", session=TCPSession)

# find the admin's SYN
last_syn = {}
admin_syn = None

for p in pcap:

    if TCP not in p:
        continue
    if p[TCP].flags == "S":
        last_syn[p[TCP].sport] = p #remember the latest SYN per source port
    elif HTTPRequest in p:
        req = p[HTTPRequest]
        #we recognize the admin's request by its POST to /admin/login, and we save that connection's SYN
        if req.Method == b"POST" and req.Path == b'/admin/login':
            admin_syn = last_syn.get(p[TCP].sport)
            break

#collect the trace pieces from the same host (same SYN signature)
last_syn = {}
pieces = {}

for p in pcap:
    if TCP not in p:
        continue
    if p[TCP].flags == "S":
        last_syn[p[TCP].sport] = p
    elif HTTPRequest in p:
        syn = last_syn.get(p[TCP].sport)
        if signature(syn) == signature(admin_syn):
            # split X-Trace into index and value, save it in the dict
            n, value = p[HTTPRequest].Unknown_Headers[b"X-Trace"].decode().split("-")
            pieces[int(n)] = value

# join the 8 pieces in order to build the flag
token = "".join(pieces[n] for n in range(1, 9))
print(f"netsec{{{token}}}")

