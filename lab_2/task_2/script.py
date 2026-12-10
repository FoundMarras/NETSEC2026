import subprocess

#find the C2 connection by its SNI (syncbridge.example) and read its JA4
result = subprocess.run(
    [
        "/Applications/Wireshark.app/Contents/MacOS/tshark", "-r", "capture-8.pcap",
        "-Y", "tls.handshake.extensions_server_name contains \"syncbridge.example\"",
        "-T", "fields",
        "-e", "tls.handshake.ja4",
        "-E", "separator=,",
    ],
    capture_output=True, text=True, check=True,
)

rows = []
for line in result.stdout.split():
    rows.append(line)

#the malware's JA4
malware_ja4 = rows[0]

#find all connection with the same JA4 and read their SNI
result = subprocess.run(
    [
        "/Applications/Wireshark.app/Contents/MacOS/tshark", "-r", "capture-8.pcap",
        "-Y", f"tls.handshake.ja4 == \"{malware_ja4}\"",
        "-T", "fields",
        "-e", "tls.handshake.extensions_server_name",
        "-E", "separator=,",
    ],
    capture_output=True, text=True, check=True,
)

# take the first label of each SNI and join them to build the flag
token = ""
for line in result.stdout.split():
    token += line.split('.')[0]

token = f"netsec{{{token}}}"
print(token)

