#!/usr/bin/env bash
# Runs a manage.py command on the LIVE database, e.g. ./live.sh migrate
set -euo pipefail
cd "$(dirname "$0")"

exec pipenv run bash -c '
  : "${LIVE_DATABASE_URL:?Set LIVE_DATABASE_URL in backend/.env}"
  read -rp "Run \"$*\" on the LIVE database? Type live to continue: " answer
  [ "$answer" = live ] || exit 1
  DATABASE_URL="$LIVE_DATABASE_URL" exec python manage.py "$@"
' live "$@"
