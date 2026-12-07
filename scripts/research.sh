#!/usr/bin/env bash
# Ejecuta cada consulta de research/consultas sobre la última release; las que dependen de datasets ausentes se omiten con aviso.
set -uo pipefail

query_dir="${QUERY_DIR:-research/consultas}"
error_log="$(mktemp)"
trap 'rm -f "$error_log"' EXIT

for query_file in "$query_dir"/*.sql; do
    echo "== $(basename "$query_file"): $(head -1 "$query_file" | sed 's/^-- //')"
    hazardcommons query --file "$query_file" 2>"$error_log" || echo "   (omitida: $(tail -1 "$error_log"))"
done
hazardcommons cite
