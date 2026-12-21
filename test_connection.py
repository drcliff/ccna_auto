import requests
import urllib3

# Suppress SSL warnings for sandbox (safe in lab, not in production)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

host     = "sandbox-iosxe-recomm-1.cisco.com"
username = "crostt"
password = "Uj5N3%JqOn5c!Vw5"

url = f"https://{host}/restconf/data/ietf-interfaces:interfaces"

response = requests.get(
    url,
    auth=(username, password),
    headers={"Accept": "application/yang-data+json"},
    verify=False
)

print("Status code:", response.status_code)

if response.status_code == 200:
    print("SUCCESS - your lab is connected to a real Cisco device!")
else:
    print("Something went wrong:", response.text[:200])