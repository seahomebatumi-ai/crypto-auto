#!/usr/bin/env bash
#
# vps/deploy.sh — the deployer's tick (TZ-54 B8, TZ-55 §12.9, TZ-56 §12.5). Installed as
# /usr/local/libexec/crypto-auto/deploy.sh and run by crypto-deploy.timer.
# Merge is deployment (contract §7 item 15): this acts on origin/main only, and
# installs a vps tree only when every commit that changed vps/ since the one it last
# accepted carries GitHub's signature. A new tree is tried beside the clone first (TZ-109):
# every unit starts its program from the clone, so a tree that fails never stands there.
#
#   deploy.sh                                one tick
#   deploy.sh --check                        steps 2 and 4 only, on the deployer's clone
#   deploy.sh --check <clone> <gnupghome>    step 4 only, on <clone> with <gnupghome> as the
#                                            signers: no fetch and no lock
#
# --check prints `deploy: check base=<h> commits=<n> unsigned=<k> signed=<yes|no>` and exits
# 0 when unsigned=0, 1 otherwise; it fast-forwards, writes and installs nothing.
#
set -euo pipefail
export HOME="${HOME:-/root}"

CLONE=/srv/crypto-auto
LOCK=/run/lock/crypto-auto-git.lock
MARKER=/var/lib/crypto-auto/deployed-vps-tree
REFUSED=/var/lib/crypto-auto/refused-vps-tree
OUTBOX=/var/spool/crypto-auto/outbox
# GitHub's own signing key, installed outside the repository and never read from
# the tree it verifies (contract §7 item 15).
SIGNERS=/etc/crypto-auto/gnupg
# S10 of TZ-54 §12.1 and S11 of TZ-55 §12.1, as JSON \u escapes (rule 6).
S10_JSON='\u041e\u0431\u043d\u043e\u0432\u043b\u0435\u043d\u0438\u0435 \u0441\u0435\u0440\u0432\u0435\u0440\u0430 \u043d\u0435 \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u043e: \u0441\u0430\u043c\u043e\u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u043d\u0435 \u043f\u0440\u043e\u0448\u043b\u0430.'
S11_JSON='\u041e\u0431\u043d\u043e\u0432\u043b\u0435\u043d\u0438\u0435 \u0441\u0435\u0440\u0432\u0435\u0440\u0430 \u043d\u0435 \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u043e: \u0438\u0437\u043c\u0435\u043d\u0435\u043d\u0438\u0435 \u043d\u0435 \u043f\u043e\u0434\u043f\u0438\u0441\u0430\u043d\u043e GitHub.'

mode="${1-}"
case "$mode:$#" in
    :0|--check:1) ;;
    --check:3) CLONE="$2"; SIGNERS="$3" ;;
    *) echo "usage: deploy.sh [--check [<clone> <gnupghome>]]" >&2; exit 9 ;;
esac

# Writes <content> to <target> through a temporary file beside it and a rename;
# on failure both are removed (inv. 72).
atomic_write() {   # <target> <content> <mode>
    local tmp
    tmp="$(mktemp "$(dirname -- "$1")/.$(basename -- "$1").XXXXXX")" || return 1
    if printf '%s' "$2" > "$tmp" && chmod "$3" "$tmp" && mv -f -- "$tmp" "$1"; then
        return 0
    fi
    rm -f -- "$tmp" "$1"
    return 1
}

# The Boss is told once per refused tree, whichever the reason: the notice goes to
# the outbox only when the refused-tree marker differs from <tree>, and <tree> is
# then written there.
tell_once() {   # <tree> <JSON-escaped text>
    local refused ms
    refused="$(cat "$REFUSED" 2>/dev/null || true)"
    if [ "$refused" != "$1" ]; then
        ms="$(date +%s%3N)"
        atomic_write "$OUTBOX/$ms-notice-$$.json" "{\"kind\":\"notice\",\"text\":\"$2\",\"created_ms\":$ms}" 0640 || true
        atomic_write "$REFUSED" "$1" 0644
    fi
}

signed() {   # <commit>
    [ -n "$1" ] && GNUPGHOME="$SIGNERS" git -C "$CLONE" verify-commit "$1" >/dev/null 2>&1
}

# Step 4: every commit on origin/main's first-parent line that changed vps/ since the
# clone's HEAD — the commit this deployer last accepted — is verified: a merged pull
# request or a Boss upload, never a branch's own commit, and never the newest alone
# (contract §7 item 15). Sets base, commits, unsigned and newest_unsigned; a git failure
# ends the script non-zero, so an unread range never passes.
range_check() {
    local list c
    base="$(git -C "$CLONE" rev-parse HEAD)"
    list="$(git -C "$CLONE" log --first-parent --format=%H "$base..origin/main" -- vps)"
    commits=0
    unsigned=0
    newest_unsigned=""
    for c in $list; do
        commits=$((commits + 1))
        if ! signed "$c"; then
            unsigned=$((unsigned + 1))
            [ -n "$newest_unsigned" ] || newest_unsigned="$c"
        fi
    done
}

# 1. A run is active: the tick is skipped.
if [ "$mode" != "--check" ] && [ -e /run/crypto-run ]; then
    echo "deploy: run active, tick skipped"
    exit 0
fi

# 2. Under the git lock: fetch — except a check on a named clone, which takes neither.
if [ "$#" -ne 3 ]; then
    exec 9>"$LOCK"
    flock 9
    git -C "$CLONE" fetch -q origin main
fi

if [ "$mode" = "--check" ]; then
    range_check
    if [ "$unsigned" -eq 0 ]; then
        echo "deploy: check base=$base commits=$commits unsigned=0 signed=yes"
        exit 0
    fi
    echo "deploy: check base=$base commits=$commits unsigned=$unsigned signed=no"
    exit 1
fi

# 3. No vps tree on origin/main: log it, fast-forward (TZ-54's behaviour).
tree="$(git -C "$CLONE" rev-parse -q --verify 'origin/main:vps' 2>/dev/null || true)"
if [ -z "$tree" ]; then
    echo "deploy: no vps tree on origin/main"
    git -C "$CLONE" merge -q --ff-only origin/main
    exit 0
fi

# 4. Every vps commit since the one last accepted must carry GitHub's signature;
#    any one unverified: no fast-forward and no install (contract §7 item 15).
range_check
if [ "$unsigned" -ne 0 ]; then
    echo "deploy: unsigned vps commit $newest_unsigned, not installed"
    tell_once "$tree" "$S11_JSON"
    exit 1
fi

# 5. A vps tree that moved is tried from a copy of origin/main; red, the clone keeps the commit it stands on, and so
#    does every unit. An installer that knows no --test (exit 9) is an older tree's, put back by a rollback: it tests
#    the tree itself as it installs. The refused-tree marker serves this refusal, step 7's and step 4's.
deployed="$(cat "$MARKER" 2>/dev/null || true)"
how=--tested
if [ "$tree" != "$deployed" ]; then
    stage="$(mktemp -d /var/tmp/crypto-stage.XXXXXX)"
    trap 'rm -rf -- "$stage"' EXIT
    git -C "$CLONE" archive origin/main | tar -x -C "$stage"
    code=0
    bash "$stage/vps/install.sh" --test || code=$?
    if [ "$code" -eq 9 ]; then
        how=""
    elif [ "$code" -ne 0 ]; then
        tell_once "$tree" "$S10_JSON"
        echo "deploy: vps tree $tree refused, the clone stays at $base"
        exit 1
    fi
fi

# 6. Fast-forward; install only when the vps tree moved.
git -C "$CLONE" merge -q --ff-only origin/main
if [ "$tree" = "$deployed" ]; then
    echo "deploy: vps tree $tree already installed"
    exit 0
fi

# 7. Install what step 5 passed.
if bash "$CLONE/vps/install.sh" ${how:+"$how"}; then
    atomic_write "$MARKER" "$tree" 0644
    echo "deploy: installed vps tree $tree"
    exit 0
fi
tell_once "$tree" "$S10_JSON"
echo "deploy: install refused for vps tree $tree"
exit 1
