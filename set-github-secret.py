"""Put the Cloudflare token into the GitHub repo as an Actions secret.

A secret set through the API has to be ENCRYPTED with the repository's
public key before it is sent, and the value is never returned by GitHub
afterwards - which is the point of it.

The encryption is libsodium's sealed box: the public key from
`GET /repos/{owner}/{repo}/actions/secrets/public-key` is used to seal the
value, and only the repository can open it.

Usage:
    python3 set-github-secret.py
"""

import base64
import json
import pathlib
import subprocess
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
OWNER = "eyadshaar"
REPO = "etouchwebstudio"
SECRET = "CLOUDFLARE_API_TOKEN"


def gh_token():
    out = subprocess.run(
        ["grep", "^GITHUB_TOKEN=", str(pathlib.Path.home() / ".hermes/.env")],
        capture_output=True, text=True).stdout
    return out.split("=", 1)[1].strip()


def cf_token():
    out = subprocess.run(
        ["security", "find-generic-password", "-s", "cf-acc2", "-w"],
        capture_output=True, text=True).stdout
    return out.strip()


def api(path, token, method="GET", body=None):
    req = urllib.request.Request(
        f"https://api.github.com{path}", method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "Accept": "application/vnd.github+json"})
    return json.loads(urllib.request.urlopen(req, timeout=20).read())


def main():
    token = gh_token()
    value = cf_token()
    if not token or not value:
        print("  missing a token")
        return 1

    base = f"/repos/{OWNER}/{REPO}"
    pk = api(base + "/actions/secrets/public-key", token)
    print("  key_id:", pk["key_id"])

    import nacl.bindings as B
    sealed = base64.b64encode(
        B.crypto_box_seal(value.encode(), base64.b64decode(pk["key"]))).decode()

    r = api(base + f"/actions/secrets/{SECRET}", token, "PUT",
            {"encrypted_value": sealed, "key_id": pk["key_id"], "secret": ""})
    print("  set:", r.get("state", r.get("message", "?")))

    names = api(base + "/actions/secrets", token)
    print("  secrets on the repo:",
          [s["name"] for s in names.get("secrets", [])])
    return 0


if __name__ == "__main__":
    sys.exit(main())
