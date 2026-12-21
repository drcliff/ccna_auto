# inventory.py - simple device inventory

devices = {
    "router1": "10.0.0.1",
    "switch1": "10.0.0.2",
    "firewall1": "10.0.0.3",
}

for name, ip in devices.items():
    print(f"{name:15} {ip}")