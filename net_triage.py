#!/usr/bin/env python3
import socket
import ssl
import sys
import time
import urllib.request
from datetime import datetime, timezone

def run_triage(hostname):
    print(f"\n=== NETWORK & API TRIAGE REPORT: {hostname} ===")
    print(f"Timestamp (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}")

    # 1. DNS Resolution Check
    try:
        ip_address = socket.gethostbyname(hostname)
        print(f"[PASS] DNS Resolution: {hostname} -> {ip_address}")
    except socket.gaierror as e:
        print(f"[FAIL] DNS Resolution: Could not resolve '{hostname}' ({e})")
        return

    # 2. TCP Port 443 Reachability
    try:
        with socket.create_connection((hostname, 443), timeout=5):
            print("[PASS] TCP Port 443: Open and accepting connections")
    except Exception as e:
        print(f"[FAIL] TCP Port 443: Connection failed ({e})")
        return

    # 3. SSL/TLS Certificate Expiration Check
    try:
        context = ssl.create_default_context()
        with socket.create_connection((hostname, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                expire_str = cert["notAfter"]
                expire_date = datetime.strptime(expire_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                days_left = (expire_date - datetime.now(timezone.utc)).days
                print(f"[PASS] SSL Certificate: Valid ({days_left} days remaining, expires {expire_str})")
    except Exception as e:
        print(f"[FAIL] SSL Certificate: Verification error ({e})")

    # 4. HTTPS Response & Latency Check
    url = f"https://{hostname}"
    try:
        start = time.perf_counter()
        req = urllib.request.Request(url, headers={"User-Agent": "net-triage-cli/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
            print(f"[PASS] HTTPS Request: Status {resp.status} OK ({elapsed_ms} ms)")
    except Exception as e:
        print(f"[FAIL] HTTPS Request: Failed ({e})")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "github.com"
    run_triage(target)
