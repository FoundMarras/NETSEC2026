import subprocess

#extract the btatt.value of ENV-MeetingRoom's log notifications
result = subprocess.run(
    [
        "/Applications/Wireshark.app/Contents/MacOS/tshark","-2", "-r", "capture-8.pcap",
        "-Y", '(((bluetooth.src == a4:c1:38:78:a5:0a) && (_ws.col.info == "Rcvd Handle Value Notification, Handle: 0x0030 (Unknown: Unknown)")) && (btatt.uuid128 == 6e:40:00:01:b5:a3:f3:93:e0:a9:e5:0e:24:dc:41:79)) && (btatt.opcode == 0x1b)',
        "-T", "fields",
        "-e", "btatt.value",
        "-E", "separator=,",
    ],
    capture_output=True, text=True,
)

rows = result.stdout

values={}

for row in rows.splitlines():
    number = bytes.fromhex(row.strip())[:2]
    seq = int.from_bytes(number, byteorder="little") #first 2 bytes = sequence number
    text= bytes.fromhex(row.strip())
    values[seq] = text[2:] # the rest is the text

stringa=b""

#concatenate the pieces in seq order to rebuild the log
for value in sorted(values):
    stringa+= values.get(value)

print(str(stringa))
