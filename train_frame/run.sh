#!/usr/bin/with-contenv bashio
export TRAINFRAME_DATA=/data
export TRAINFRAME_CACHE_DIR=/data
export TRAINFRAME_INGRESS=1
export PYTHONUNBUFFERED=1
cd /app || exit 1
bashio::log.info "Train Frame starts"
exec python3 -m trainframe
