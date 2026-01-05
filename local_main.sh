#!/usr/bin/env bash
set -euo pipefail

# --------- common env ----------
export MODE=rpc

# View (HTTP + View-RPC callback)
export HTTP_HOST=127.0.0.1
export HTTP_PORT=5001
export VIEW_RPC_BIND_HOST=0.0.0.0
export VIEW_RPC_ADVERTISE_HOST=127.0.0.1
export VIEW_RPC_PORT=7001
export VIEW_TIMEOUT_S=8.0

# Controller (RPC)
export CONTROLLER_RPC_HOST=127.0.0.1
export CONTROLLER_RPC_PORT=7002

# Controller callback target (WDP + Aggregator callbacks land on Controller skeleton)
export CONTROLLER_CALLBACK_HOST=127.0.0.1
export CONTROLLER_CALLBACK_PORT=7002

# Aggregator (RPC)
export AGG_RPC_HOST=127.0.0.1
export AGG_RPC_PORT=7003

# WDP targets (Controller -> WDP routing per api_id)
export WDP1_HOST=127.0.0.1; export WDP1_PORT=7101
export WDP2_HOST=127.0.0.1; export WDP2_PORT=7102
export WDP3_HOST=127.0.0.1; export WDP3_PORT=7103

# WDP bind defaults; we will override per process below with WDP_RPC_PORT
export WDP_RPC_HOST=127.0.0.1

# API keys for WDPs
export WEATHERAPI_KEY="ec00def640b94f0684f134727252312"

mkdir -p .logs

cleanup() {
  echo ""
  echo "Stopping processes..."
  jobs -p | xargs -r kill
}
trap cleanup EXIT

echo "Starting Aggregator on ${AGG_RPC_HOST}:${AGG_RPC_PORT}"
python -m src.application.aggregator.main > .logs/aggregator.log 2>&1 &

echo "Starting Controller on ${CONTROLLER_RPC_HOST}:${CONTROLLER_RPC_PORT}"
python -m src.application.controller.main > .logs/controller.log 2>&1 &

echo "Starting WDP#1 on ${WDP_RPC_HOST}:7101"
( export WDP_RPC_PORT=7101; python -m src.application.wdp.main ) > .logs/wdp1.log 2>&1 &

echo "Starting WDP#2 on ${WDP_RPC_HOST}:7102"
( export WDP_RPC_PORT=7102; python -m src.application.wdp.main ) > .logs/wdp2.log 2>&1 &

echo "Starting WDP#3 on ${WDP_RPC_HOST}:7103"
( export WDP_RPC_PORT=7103; python -m src.application.wdp.main ) > .logs/wdp3.log 2>&1 &

echo "Starting View on ${HTTP_HOST}:${HTTP_PORT} (view-rpc bind ${VIEW_RPC_BIND_HOST}:${VIEW_RPC_PORT}, advertise ${VIEW_RPC_ADVERTISE_HOST}:${VIEW_RPC_PORT})"
python -m src.application.view.main > .logs/view.log 2>&1 &

echo ""
echo "All started."
echo "Open: http://127.0.0.1:${HTTP_PORT}/"
echo ""
echo "Logs: tail -f .logs/controller.log  (or view.log, wdp1.log, wdp2.log, wdp3.log, aggregator.log)"
echo ""
echo "Press Ctrl+C to stop all."
wait