from scapy.all import *
from scapy.layers.http import * 

def signature(p):
    p_dict = dict(p[TCP].options)
    return (p[IP].ttl,p[TCP].window,p_dict.get("MSS"),p_dict.get("WScale"),[name for name,value in p[TCP].options])


pcap = sniff(offline = "capture-8.pcap", session=TCPSession)

last_syn = {}
admin_syn = None

for p in pcap:

    if TCP not in p:
        continue
    if p[TCP].flags == "S":
        last_syn[p[TCP].sport] = p
    elif HTTPRequest in p:
        req = p[HTTPRequest]
        if req.Method == b"POST" and req.Path == b'/admin/login':
            admin_syn = last_syn.get(p[TCP].sport)
            break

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
            n, value = p[HTTPRequest].Unknown_Headers[b"X-Trace"].decode().split("-")
            pieces[int(n)] = value

token = "".join(pieces[n] for n in range(1, 9))
print(f"netsec{{{token}}}")

