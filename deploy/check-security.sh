#!/bin/bash
# Tries what a break-in would try, as the demo's own users, and checks that it
# is blocked. Changes nothing. Run on the VM after update.sh:
#   sudo bash /opt/what-to-wear/deploy/check-security.sh
set -u
[[ $EUID -eq 0 ]] || { echo "run this with sudo"; exit 1; }

failed=0
pass() { echo "  ok    $1"; }
fail() { echo "  FAIL  $1"; failed=1; }

# can this user open a connection?
connects() {
    setpriv --reuid "$1" --regid "$1" --clear-groups \
        timeout 4 bash -c ": < /dev/tcp/$2/$3" 2>/dev/null
}

allowed() {
    if connects "$1" "$2" "$3"; then pass "$1 can reach $4"; else fail "$1 can't reach $4"; fi
}

# root tries first: a blocked result means nothing if the target is down
blocked() {
    if ! connects root "$2" "$3"; then
        echo "  skip  $4 isn't answering, so there's nothing to test"
    elif connects "$1" "$2" "$3"; then fail "$1 can reach $4"
    else pass "$1 is kept away from $4"; fi
}

echo "Visitors' sessions"
for port in 5001 5003 5005 5006 5007; do
    allowed wear-web 127.0.0.1 $port "the service on port $port"
done
blocked wear-web 127.0.0.1 2019 "Caddy's admin controls"
blocked wear-web 127.0.0.1 3491 "the chat server"
blocked wear-web 127.0.0.1 22 "SSH"
blocked wear-web 169.254.169.254 80 "Google Cloud metadata"
blocked wear-web api.open-meteo.com 443 "the internet"

echo "Microservices"
allowed wear api.open-meteo.com 443 "the weather source"
blocked wear 127.0.0.1 2019 "Caddy's admin controls"
blocked wear 127.0.0.1 3491 "the chat server"
blocked wear 127.0.0.1 22 "SSH"
blocked wear 169.254.169.254 80 "Google Cloud metadata"

echo "Setup"
user=$(ps -o user:32= -C ttyd | sort -u | xargs)
if [[ "$user" == wear-web ]]; then pass "ttyd runs as wear-web"
else fail "ttyd runs as '${user:-nothing}', not wear-web"; fi

open=$(ss -Hltn | awk '{print $4}' | grep -E ':(5001|5003|5005|5006|5007|7681)$' | grep -v '^127\.0\.0\.1:')
if [[ -z "$open" ]]; then pass "nothing listens outside the VM"
else fail "listening outside the VM: $open"; fi

for name in wear wear-web; do
    if setpriv --reuid $name --regid $name --clear-groups test -w /opt/what-to-wear/main.py; then
        fail "$name can change the app's code"
    else pass "$name can't change the app's code"; fi
done

echo
if [[ $failed -eq 0 ]]; then echo "No problems found."
else echo "Something isn't protected. Take the demo offline until it's fixed."; fi
exit $failed
