import requests
import urllib3
import os

# Suppress SSL warnings - OK for a sandbox, not production
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Sandbox credentials - in production, use environment variables
HOST     = "sandbox-iosxe-recomm-1.cisco.com"
USERNAME = "crostt"
PASSWORD = "Uj5N3%JqOn5c!Vw5"

BASE_URL = f"https://{HOST}/restconf/data"
HEADERS  = {
    "Accept":       "application/yang-data+json",
    "Content-Type": "application/yang-data+json",
}

def get_hostname():
    """Fetch the device hostname via RESTCONF."""
    url = f"{BASE_URL}/Cisco-IOS-XE-native:native/hostname"

    resp = requests.get(
        url,
        auth=(USERNAME, PASSWORD),
        headers=HEADERS,
        verify=False,
        timeout=10,
    )

    print(f"Status code: {resp.status_code}")

    if resp.status_code == 200:
        data = resp.json()
        hostname = data.get("Cisco-IOS-XE-native:hostname", "unknown")
        print(f"Device hostname: {hostname}")
    else:
        print(f"Error: {resp.text[:200]}")


def get_interfaces():
    """Fetch all interfaces from the device."""
    url = f"{BASE_URL}/ietf-interfaces:interfaces"

    resp = requests.get(
        url,
        auth=(USERNAME, PASSWORD),
        headers=HEADERS,
        verify=False,
        timeout=10,
    )

    resp.raise_for_status()   # raises on 4xx / 5xx

    data = resp.json()
    interfaces = data.get("ietf-interfaces:interfaces", {}) \
                     .get("interface", [])

    print(f"\nFound {len(interfaces)} interfaces:")
    print(f"{'Name':<25} {'Type':<30} {'Enabled'}")
    print("-" * 65)
    for iface in interfaces:
        name    = iface.get("name", "?")
        iftype  = iface.get("type", "?").split(":")[-1]
        enabled = iface.get("enabled", False)
        print(f"{name:<25} {iftype:<30} {enabled}")


def demo_error_handling():
    """Demonstrate error handling with a bad URL."""
    url = f"{BASE_URL}/ietf-interfaces:interfaces/interface=DOESNOTEXIST"

    try:
        resp = requests.get(
            url,
            auth=(USERNAME, PASSWORD),
            headers=HEADERS,
            verify=False,
            timeout=10,
        )
        resp.raise_for_status()
        print("Got data:", resp.json())

    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        print(f"Status code was: {resp.status_code}")
        if resp.status_code == 404:
            print("  -> Interface not found - check the name")
        elif resp.status_code == 401:
            print("  -> Authentication failed - check credentials")

    except requests.exceptions.Timeout:
        print("Request timed out - is the sandbox reachable?")

    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}")


def demo_pagination():
    """
    Simulate pagination - Meraki and Catalyst Center both paginate.
    This mock shows the pattern you'll use with real APIs.
    """
    # Simulating 3 pages of 2 devices each, then empty
    mock_pages = [
        {"devices": ["router1", "router2"], "next": True},
        {"devices": ["switch1", "switch2"], "next": True},
        {"devices": ["fw1", "fw2"],         "next": False},
    ]
    page_iter = iter(mock_pages)

    all_devices = []
    page = 1

    while True:
        # In real code: resp = requests.get(url, params={"page": page}, ...)
        # Here we use the mock
        batch_data = next(page_iter, {"devices": [], "next": False})
        batch = batch_data["devices"]

        if not batch:
            break

        print(f"  Page {page}: got {batch}")
        all_devices.extend(batch)
        page += 1

        if not batch_data["next"]:
            break

    print(f"\nTotal devices across all pages: {len(all_devices)}")
    print(f"Devices: {all_devices}")


if __name__ == "__main__":
    get_hostname()
    get_interfaces()
    demo_error_handling()
    demo_pagination()