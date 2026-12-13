#!/bin/bash
# Crea i ruoli applicativi (LOGIN) con le password prese dalle variabili d'ambiente.
# Il file NON è eseguibile di proposito: l'entrypoint di Postgres lo "sorgente",
# così le variabili d'ambiente restano disponibili.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v ingestione="${INGESTIONE_PASSWORD:-ingestione_locale}" \
  -v portale_soci="${PORTALE_SOCI_PASSWORD:-portale_soci_locale}" \
  -v portale_interno="${PORTALE_INTERNO_PASSWORD:-portale_interno_locale}" \
  -v economico="${ECONOMICO_PASSWORD:-economico_locale}" \
  -v ml="${ML_PASSWORD:-ml_locale}" <<-'EOSQL'
-- Ogni servizio usa il proprio ruolo: così i permessi limitano i danni di un errore
CREATE ROLE ingestione_dati_produzione LOGIN PASSWORD :'ingestione';
CREATE ROLE portale_soci LOGIN PASSWORD :'portale_soci';
CREATE ROLE portale_interno LOGIN PASSWORD :'portale_interno';
CREATE ROLE economico_finanziario LOGIN PASSWORD :'economico';
CREATE ROLE ml_worker LOGIN PASSWORD :'ml';
EOSQL
