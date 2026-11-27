#!/bin/sh
set -eu

dashboard_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$dashboard_dir/launcher.py" --desktop
