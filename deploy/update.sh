#!/bin/bash
# Gets the latest code and restarts the demo. Also does the first install.
# Run on the VM: sudo bash /opt/what-to-wear/deploy/update.sh
set -euo pipefail

APP=/opt/what-to-wear
SERVICES=(forecast icon units stations zipcodes)

# prints whether something answers at a local address, waiting while it starts
check() {
    if curl -s -o /dev/null --max-time 5 --retry 15 --retry-delay 1 --retry-connrefused "$2"; then
        echo "  $1 is running"
    else
        echo "  $1 is NOT running, see: journalctl -u $3 -n 30"
        return 1
    fi
}

# in a function so bash has read all of it before git changes this file
main() {
    cd "$APP"
    git pull --ff-only

    # accounts that can't log in: wear runs the services, wear-web the terminal
    for name in wear wear-web; do
        id "$name" &>/dev/null || useradd --system --user-group --no-create-home --shell /usr/sbin/nologin "$name"
    done
    [[ -x /usr/sbin/nft ]] || { apt-get update -q && apt-get install -yq nftables; }

    [[ -d .venv ]] || python3 -m venv .venv
    .venv/bin/pip install --quiet -r deploy/requirements.txt

    cp deploy/systemd/* /etc/systemd/system/
    systemctl daemon-reload
    local units=(wear-web)
    for name in "${SERVICES[@]}"; do units+=("wear-service@$name"); done
    systemctl enable --quiet "${units[@]}"
    systemctl restart wear-firewall "${units[@]}"

    local failed=0
    for name in "${SERVICES[@]}"; do
        local PORT
        source "deploy/ports/$name.env"
        check "$name" "http://127.0.0.1:$PORT/" "wear-service@$name" || failed=1
    done
    check "browser terminal" "http://127.0.0.1:7681/term/" wear-web || failed=1
    exit $failed
}

main
