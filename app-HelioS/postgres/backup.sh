#!/usr/bin/env bash
# Backup periodico di PostgreSQL con pg_dump.
# Ogni 24 ore salva un dump in formato custom nella cartella /backup
# e tiene solo le ultime COPIE_DA_TENERE copie.
set -euo pipefail

while true; do
  file="/backup/helios-$(date -u +%Y-%m-%d).dump"

  # Il dump viene scritto in un file temporaneo e rinominato solo se è completo.
  if pg_dump --format=custom --file="$file.tmp"; then
    mv "$file.tmp" "$file"
    echo "Backup salvato: $file"
  else
    echo "Errore: pg_dump non è riuscito, backup non salvato: $file" >&2
    rm -f "$file.tmp"
  fi

  # Cancella le copie più vecchie e tiene le COPIE_DA_TENERE più recenti.
  # Se non ci sono ancora copie, ls fallisce: il "|| true" evita che lo script si fermi.
  ls -1t /backup/helios-*.dump 2>/dev/null | tail -n +$((COPIE_DA_TENERE + 1)) | xargs -r rm -- || true

  sleep 86400
done
