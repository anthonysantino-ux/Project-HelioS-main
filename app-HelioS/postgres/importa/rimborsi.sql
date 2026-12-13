-- Legge data/rimborsi-soci-mensili.csv. La coppia (socio, mese) già presente viene aggiornata.
-- L'id_rimborso non viene letto: lo assegna il database.
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_rimborsi (
    id_socio text, mese text, condivisa_attribuita_kwh numeric, importo_stimato_eur numeric,
    conguaglio_eur numeric, importo_pagato_eur numeric, pagato_il date
) ON COMMIT DROP;
\copy ingresso_rimborsi FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO economico.rimborsi (id_socio, mese, condivisa_attribuita_kwh, importo_stimato_eur,
    conguaglio_eur, importo_pagato_eur, pagato_il)
SELECT id_socio, (mese || '-01')::date, condivisa_attribuita_kwh, importo_stimato_eur,
       conguaglio_eur, importo_pagato_eur, pagato_il
FROM ingresso_rimborsi
ON CONFLICT (id_socio, mese) DO UPDATE SET
    condivisa_attribuita_kwh = EXCLUDED.condivisa_attribuita_kwh,
    importo_stimato_eur = EXCLUDED.importo_stimato_eur,
    conguaglio_eur = EXCLUDED.conguaglio_eur,
    importo_pagato_eur = EXCLUDED.importo_pagato_eur,
    pagato_il = EXCLUDED.pagato_il;
