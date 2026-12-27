#!/usr/bin/env bash
set -euo pipefail
export POSTGRES_PASSWORD=$(openssl rand -hex 18)
export MYSQL_PASSWORD=$(openssl rand -hex 18)
pg=
my=
cleanup() {
  if [[ -n "$pg" ]]; then docker rm -f "$pg" >/dev/null; fi
  if [[ -n "$my" ]]; then docker rm -f "$my" >/dev/null; fi
}
trap cleanup EXIT
pg=$(docker run --rm -d --tmpfs /var/lib/postgresql/data -e POSTGRES_PASSWORD -e POSTGRES_USER=guest -e POSTGRES_DB=demo -p 127.0.0.1::5432 postgres:17-alpine)
my=$(docker run --rm -d --tmpfs /var/lib/mysql -e MYSQL_RANDOM_ROOT_PASSWORD=yes -e MYSQL_DATABASE=demo -e MYSQL_USER=guest -e MYSQL_PASSWORD -p 127.0.0.1::3306 mysql:8.4)
for i in {1..90}; do
  if docker exec "$pg" pg_isready -h 127.0.0.1 -U guest -d demo >/dev/null && docker exec "$my" mysqladmin ping -h 127.0.0.1 --silent >/dev/null 2>&1; then break; fi
  sleep 1
done
export GRUBY_PG="postgres://guest:$POSTGRES_PASSWORD@$(docker port "$pg" 5432/tcp)/demo?sslmode=disable"
export GRUBY_MYSQL="guest:$MYSQL_PASSWORD@tcp($(docker port "$my" 3306/tcp))/demo?charset=utf8mb4"
"$@"
