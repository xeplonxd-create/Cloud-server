import urllib.request
import socket
import random
from urllib.parse import urlparse

SOURCES = [
    "https://" + "raw.githubusercontent." + "com/igareck/vpn-configs-for-russia/main/BLACK_VLESS_RUS_mobile.txt",
    "https://" + "raw.githubusercontent." + "com/kort0881/vpn-vless-configs-russia/main/githubmirror/clean/vless.txt"
]

def fetch_keys():
    keys = set()
    for url in SOURCES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                text = resp.read().decode("utf-8", errors="ignore")
                for line in text.splitlines():
                    line = line.strip()
                    if line.startswith("vless://"):
                        keys.add(line)
        except Exception:
            pass
    return list(keys)

def check_tcp(uri):
    try:
        main_part = uri[8:].split("#")[0].split("?")[0]
        host_port = main_part.split("@")[1]
        if host_port.startswith("["):
            return None
        host, port = host_port.split(":")
        port = int(port)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.5)
        res = sock.connect_ex((host, port))
        sock.close()
        return uri if res == 0 else None
    except Exception:
        return None

all_keys = fetch_keys()
random.shuffle(all_keys)
working = []

for k in all_keys[:150]:
    valid = check_tcp(k)
    if valid:
        working.append(valid)
    if len(working) >= 40:
        break

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(working))
  
