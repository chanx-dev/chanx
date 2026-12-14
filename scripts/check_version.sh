#!/usr/bin/env bash
# A commitizen pre_bump hook. The major is contract * 100 + api (https://chanx.dev/#versions):
# it refuses a major ending in 00, and a change of contract without CHANX_NEW_CONTRACT=1.
#
#   CZ_PRE_CURRENT_VERSION=201.3.0 CZ_PRE_NEW_VERSION=202.0.0 scripts/check_version.sh

set -euo pipefail

current="${CZ_PRE_CURRENT_VERSION:?run by cz bump, or set CZ_PRE_CURRENT_VERSION}"
new="${CZ_PRE_NEW_VERSION:?run by cz bump, or set CZ_PRE_NEW_VERSION}"
current_major="${current%%.*}"
new_major="${new%%.*}"

die() {
	echo "check_version: $current -> $new: $*" >&2
	exit 1
}

case "$current_major$new_major" in
*[!0-9]*) die "cannot read the major versions" ;;
esac

[ "$new_major" -ge 101 ] || die "the major must be contract * 100 + api, such as 201"
[ $((new_major % 100)) -ne 0 ] ||
	die "api goes from 1 to 99, so a major ending in 00 is not a version." \
		"A new contract starts at $((new_major + 1)).0.0, in every chanx package together"

# Before the scheme the major was the contract itself: 2.15.1 is contract 2.
if [ "$current_major" -lt 100 ]; then
	current_contract="$current_major"
else
	current_contract=$((current_major / 100))
fi
new_contract=$((new_major / 100))

if [ "$new_contract" -ne "$current_contract" ] && [ "${CHANX_NEW_CONTRACT:-}" != 1 ]; then
	die "that moves from contract $current_contract to $new_contract." \
		"A contract is released by every chanx package together, once chanx-interop" \
		"passes for all of them; set CHANX_NEW_CONTRACT=1 when that is what this is"
fi
