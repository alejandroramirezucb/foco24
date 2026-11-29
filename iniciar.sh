#!/bin/sh
PUERTO="${PORT:-8000}"
python -m proveedor --servicio "http://127.0.0.1:$PUERTO" &
exec python -m servicio --host 0.0.0.0 --puerto "$PUERTO"
