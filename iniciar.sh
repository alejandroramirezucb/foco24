#!/bin/sh
PUERTO="${PORT:-8000}"
(
  while true; do
    python -m proveedor --servicio "http://127.0.0.1:$PUERTO"
    echo '{"estado": "proveedor_detenido", "reinicio_en_s": 10}'
    sleep 10
  done
) &
exec python -m servicio --host 0.0.0.0 --puerto "$PUERTO"
