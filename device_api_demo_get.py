#!/usr/bin/env python3
"""
s05_restconf_get.py — Section 5, Lesson 3
Demonstrates IOS XE RESTCONF API:
  - Basic auth (username:password in Authorization header)
  - GET interface list via ietf-interfaces YANG model
  - GET a single interface by name
  - Pretty-print structured YANG-modeled JSON response

Requires: SANDBOX_HOST, SANDBOX_USER, SANDBOX_PASS environment variables
"""

import os
import requests
import json
import urllib3

urllib3.disable_warnings()

HOST = os.environ.get("SANDBOX_HOST", "devnetsandboxiosxec8k.cisco.com")
USER = os.environ.get("SANDBOX_USER", "crostt")
PASS = os.environ.get("SANDBOX_PASS", "IS9T%7Sjg2Q!rg7")



BASE    = f"https://{HOST}/restconf/data"
HEADERS = {
    "Accept": "application/yang-data+json",
    "Content-Type": "application/yang-data+json",
}
AUTH = (USER, PASS)

def get(path):
    """GET RESTCONF path, return parsed JSON."""
    resp = requests.get(
        f"{BASE}{path}",
        headers=HEADERS,
        auth=AUTH,
        verify=False
    )
    resp.raise_for_status()
    return resp.json()

# ── 1. GET all interfaces ─────────────────────────────────────────────────────
print("=== RESTCONF GET — All interfaces ===")
data = get("/ietf-interfaces:interfaces")
interfaces = data.get("ietf-interfaces:interfaces", {}).get("interface", [])

print(f"Total interfaces: {len(interfaces)}")
for iface in interfaces:
    name    = iface.get("name", "unknown")
    itype   = iface.get("type", "unknown").split(":")[-1]   # strip namespace
    enabled = iface.get("enabled", "unknown")
    print(f"  {name:30s}  {itype:25s}  enabled={enabled}")

# ── 2. GET a specific interface ───────────────────────────────────────────────
print("\n=== RESTCONF GET — GigabitEthernet1 detail ===")
gi1 = get("/ietf-interfaces:interfaces/interface=GigabitEthernet1")
iface_data = gi1.get("ietf-interfaces:interface", [])
if isinstance(iface_data, list):
    iface_data = iface_data[0]

print(json.dumps(iface_data, indent=2))

# ── 3. GET device hostname via Cisco-IOS-XE-native ───────────────────────────
print("\n=== RESTCONF GET — Device hostname ===")
try:
    native = get("/Cisco-IOS-XE-native:native/hostname")
    hostname = native.get("Cisco-IOS-XE-native:hostname", "unknown")
    print(f"Hostname: {hostname}")
except requests.HTTPError as e:
    print(f"(native YANG endpoint returned {e.response.status_code})")

# ── 4. Summary: reading YANG-prefixed keys ────────────────────────────────────
print("\n=== Key pattern: reading YANG namespace prefixes ===")
print("  'ietf-interfaces:interfaces'  →  module=ietf-interfaces, node=interfaces")
print("  'ietf-interfaces:interface'   →  module=ietf-interfaces, node=interface (list)")
print("  'iana-if-type:ethernetCsmacd' →  module=iana-if-type, value=ethernetCsmacd")
print("  Strip the 'module:' prefix to read the actual field name.")
