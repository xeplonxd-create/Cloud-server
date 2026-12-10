import urllib.request
import socket
import ssl
import random

PROTO = "https://"
HOST = "raw.githubusercontent." + "com/"
SOURCES = [
    PROTO + HOST + "igareck/vpn-configs-for-russia/main/BLACK_VLESS_RUS_mobile.txt",
    PROTO + HOST + "igareck/vpn-configs-for-russia/main/Vless-Reality-White-Lists-Rus-Mobile.txt",
    PROTO + HOST + "kort0881/vpn-vless-configs-russia/main/githubmirror/clean/vless.txt"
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
                    if line.startswith("vless://") and "security=reality" in line:
                        keys.add(line)
        except Exception:
            pass
    return list(keys)

def test_tls(uri):
    try:
        main_part = uri[8:].split("#")[0]
        addr_part = main_part.split("?")[0]
        query_part = main_part.split("?")[1] if "?" in main_part else ""
        
        host_port = addr_part.split("@")[1]
        if host_port.startswith("["):
            return None
        host, port = host_port.split(":")
        port = int(port)

        sni = host
        for param in query_part.split("&"):
            if param.startswith("sni="):
                sni = param.split("=")[1]
                break

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        with socket.create_connection((host, port), timeout=1.5) as sock:
            with context.wrap_socket(sock, server_hostname=sni) as ssock:
                return uri
    except Exception:
        return None

all_keys = fetch_keys()
random.shuffle(all_keys)
working = []

for k in all_keys[:300]:
    valid = test_tls(k)
    if valid:
        working.append(valid)
    if len(working) >= 40:
        break

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(working))
    
