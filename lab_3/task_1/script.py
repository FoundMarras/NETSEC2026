import subprocess

result = subprocess.run(
    [
        "hcxpcapngtool","-o","output.hc22000","capture-8.pcap"
    ],
)

result2 = subprocess.run(
    [
        "hashcat","-m","22000","-a","3","output.hc22000","Acme?d?d?d?d?d?d"
    ],
)

candidate = subprocess.run(
    [
        "hashcat","-m","22000","-a","3","output.hc22000","--show"
    ]
)
