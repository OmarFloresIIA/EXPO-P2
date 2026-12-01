#!/usr/bin/env bash
set -e

# 1. Crear .env si no existe
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Se creo .env desde .env.example (puedes cambiar las claves cuando gustes)."
fi

# Cargar variables de .env (quitando posibles retornos de carro \r de Windows)
set -a
# shellcheck disable=SC1091
source <(tr -d '\r' < .env)
set +a

# 2. Levantar PostgreSQL en Docker
echo ""
echo "[1/3] Levantando PostgreSQL 17 en Docker..."
docker compose up -d

echo "Esperando a que PostgreSQL acepte conexiones..."
for i in $(seq 1 20); do
  if docker compose exec -T db pg_isready -U postgres -d ventas_industriales >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

# 3. Preparar Python, cargar datos y aplicar migracion 003 (3FN/BCNF)
echo ""
echo "[2/3] Preparando entorno Python y cargando datos..."
if [ ! -f ".venv/Scripts/python.exe" ]; then
  python -m venv .venv
  .venv/Scripts/python.exe -m pip install -r backend/requirements.txt
fi

.venv/Scripts/python.exe db/poblar.py

YA_NORM=$(MSYS_NO_PATHCONV=1 docker compose exec -T db psql -U postgres -d ventas_industriales -tAc "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema='public' AND table_name='modelo_producto');" | tr -d '[:space:]')
if [ "$YA_NORM" != "t" ]; then
  echo "Aplicando migracion 003-normalizacion.sql (10 tablas en 3FN/BCNF)..."
  MSYS_NO_PATHCONV=1 docker compose exec -T db psql -U postgres -d ventas_industriales -v ON_ERROR_STOP=1 -f /scripts/003-normalizacion.sql
fi

# 4. Iniciar la API local
echo ""
echo "[3/3] Iniciando API en http://127.0.0.1:${API_PORT:-5000} ..."
echo "Prueba en tu navegador: http://127.0.0.1:${API_PORT:-5000}/salud"
.venv/Scripts/python.exe backend/app.py
