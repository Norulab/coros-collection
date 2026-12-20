#!/bin/sh
set -eu
: "${COROSLINK:?CorosLink source required}"
: "${TEMPLATE:?PACE Pro SIMPLE template required}"
for slug in quai-08 balise magnetique motel-59 ligne-de-fuite; do
  python3 assets.py "$slug" "assets/$slug"
  python3 construire.py "$slug" "$TEMPLATE" --sortie "dist/$slug"
  node exporter.cjs "$COROSLINK" "dist/$slug"
  node verifier.cjs "$COROSLINK" "dist/$slug"
done
