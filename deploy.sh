#!/bin/bash
# Deploy the ETouch Web Studio site.
#
# The order matters:
#
#   1. version-assets.py  - the CSS and JS filenames carry a hash of
#                            their contents, so a changed file gets a new
#                            URL and the browser fetches it. Without
#                            this, a changed stylesheet is never picked
#                            up: /assets/* is served `immutable` for a
#                            year, and the browser keeps last year's
#                            copy.
#   2. check-assets.py     - refuses to deploy if a page points at a
#                            stale version, references a file that does
#                            not exist, has unbalanced markup, or has a
#                            card outside its grid.
#   3. wrangler deploy     - only if the check passed.
#
# Usage: ./deploy.sh
set -e

cd "$(dirname "$0")"

echo "==> versioning the assets"
python3 version-assets.py

echo
echo "==> checking"
python3 check-assets.py

echo
echo "==> deploying"
export CLOUDFLARE_ACCOUNT_ID="802bc7bcc08691a9c620397cf3241d69"
export CLOUDFLARE_API_TOKEN="$(security find-generic-password -s cf-acc2 -w)"
npx wrangler pages deploy . --project-name=etouchwebstudio --branch=main

echo
echo "==> done. verify with:"
echo "    curl -s https://etouchwebstudio.com/ | grep -c 'project-card'"
