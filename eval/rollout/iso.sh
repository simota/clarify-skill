#!/bin/sh
# iso.sh <rundir> <cmd...> — run cmd in private mounts: sees only its own run directory (as /mnt/run),
# not $HIDE (the directory holding this checkout), not sibling runs, not the invoking user's ~/.claude. Needs root (unshare -m).
R=$1; shift
exec unshare -m sh -c '
mkdir -p /mnt/run && mount --bind "$0" /mnt/run && cd / || exit 97
for d in "$HIDE" "$REAL_CLAUDE" /tmp; do [ ! -d "$d" ] || mount -t tmpfs none "$d" || exit 97; done
cd /mnt/run/repo && exec "$@"' "$R" "$@"
