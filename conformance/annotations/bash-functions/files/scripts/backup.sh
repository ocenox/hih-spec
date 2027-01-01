#!/usr/bin/env bash
# @hih intent: The database’s nightly backup.

set -euo pipefail

# @hih intent: Creates a dump.
# @hih boundary: Read-only database access
dump_db() {
  pg_dump "$1"   # @hih invariant: Dump is consistent
}

# @hih intent: Helper function.
function _rotate {
  echo "# @hih intent: not a comment"
}
