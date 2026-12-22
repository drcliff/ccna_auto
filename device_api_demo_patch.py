#!/usr/bin/env python3
"""
s05_restconf_patch.py — Section 5, Lesson 3
Demonstrates IOS XE RESTCONF PATCH:
  - Update interface description using HTTP PATCH
  - Verify the change with a subsequent GET
  - Demonstrates PUT (full replace) vs PATCH (partial update)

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

IFACE = "GigabitEthernet3"

def get(path):
    resp = requests.get(f"{BASE}{path}", headers=HEADERS, auth=AUTH, verify=False)
    resp.raise_for_status()
    return resp.json()

def patch(path, payload):
    resp = requests.patch(f"{BASE}{path}", headers=HEADERS, auth=AUTH,
                          json=payload, verify=False)
    return resp

def put(path, payload):
    resp = requests.put(f"{BASE}{path}", headers=HEADERS, auth=AUTH,
                        json=payload, verify=False)
    return resp

# ── 1. Read current state ─────────────────────────────────────────────────────
print(f"=== Step 1: Current state of {IFACE} ===")
current = get(f"/ietf-interfaces:interfaces/interface={IFACE}")
iface   = current.get("ietf-interfaces:interface", [{}])
if isinstance(iface, list):
    iface = iface[0]

print(f"  Name       : {iface.get('name')}")
print(f"  Description: {iface.get('description', '(none)')}")
print(f"  Enabled    : {iface.get('enabled')}")

# ── 2. PATCH — update description only ───────────────────────────────────────
print(f"\n=== Step 2: PATCH description on {IFACE} ===")

patch_payload = {
    "ietf-interfaces:interface": {
        "name": IFACE,
        "description": "RESTCONF-demo-updated"
    }
}

r = patch(f"/ietf-interfaces:interfaces/interface={IFACE}", patch_payload)
print(f"  HTTP status: {r.status_code}")
if r.status_code in (200, 204):
    print("  PATCH succeeded (204 No Content = change applied, no body returned)")
else:
    print(f"  PATCH failed: {r.text[:200]}")

# ── 3. Verify ─────────────────────────────────────────────────────────────────
print(f"\n=== Step 3: Verify — re-read {IFACE} ===")
updated = get(f"/ietf-interfaces:interfaces/interface={IFACE}")
iface2  = updated.get("ietf-interfaces:interface", [{}])
if isinstance(iface2, list):
    iface2 = iface2[0]

print(f"  Description now: {iface2.get('description', '(none)')}")

# ── 4. Explain PUT vs PATCH ───────────────────────────────────────────────────
print("\n=== PUT vs PATCH — the key difference ===")
print("  PATCH: sends only the fields you want to change")
print("         → other fields on the resource are untouched")
print("  PUT  : sends the complete resource definition")
print("         → any field you omit may be reset to default")
print("  For updating one field, PATCH is safer.")
print("  For replacing a full resource, PUT is the right verb.")
