#!/usr/bin/env sh
set -eu

: "${SERVICE:=view}"

case "$SERVICE" in
  view)
    exec python -m src.application.view.main
    ;;
  controller)
    exec python -m src.application.controller.main
    ;;
  wdp)
    exec python -m src.application.wdp.main
    ;;
  aggregator)
    exec python -m src.application.aggregator.main
    ;;
  *)
    echo "Unknown SERVICE='$SERVICE' (use: view|controller|wdp|aggregator)" >&2
    exit 2
    ;;
esac