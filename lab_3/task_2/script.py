import subprocess

def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))

result = subprocess.run(
    [
        "/Applications/Wireshark.app/Contents/MacOS/tshark", "-r", "capture-8.pcap",
        "-Y", 'wlan.fc.protected==1 && wlan.ta==a4:83:e7:06:57:69',
        "-T", "fields",
        "-e", "frame.number",
        "-e","wlan.ccmp.extiv",
        "-e","data.data",
        "-E", "separator=,",
    ],
    capture_output=True, text=True, check=True,
)

rows = result.stdout

pairs = {}
for row in rows.splitlines():
    pn = row.split(",")[1]
    data = row.split(",")[2]
    if pn not in pairs:
        pairs[pn] = [data,None]
    else:
        pairs[pn][1] = data

f = open("expense-form.txt","rb").read()

for p in pairs:
    if pairs[p][1] == None :
        continue
    c1 = bytes.fromhex(pairs[p][0].replace(":", ""))
    c2 = bytes.fromhex(pairs[p][1].replace(":", ""))
    f_full = b"\x00"*48 + f
    temp = xor(xor(c1,c2),f_full)
    print(temp)
