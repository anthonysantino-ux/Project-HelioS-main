-- Legge data/anagrafica-soci.csv. Lo stesso id_socio aggiorna i dati esistenti (iban escluso).
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_soci (
    id_socio text, nome text, cognome text, denominazione text, email text, telefono text,
    tipologia text, provincia text, data_adesione date, potenza_contrattuale_kw numeric
) ON COMMIT DROP;
\copy ingresso_soci FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO anagrafica.soci (id_socio, nome, cognome, denominazione, email, telefono,
    tipologia, provincia, data_adesione, potenza_contrattuale_kw)
SELECT * FROM ingresso_soci
ON CONFLICT (id_socio) DO UPDATE SET
    nome = EXCLUDED.nome,
    cognome = EXCLUDED.cognome,
    denominazione = EXCLUDED.denominazione,
    email = EXCLUDED.email,
    telefono = EXCLUDED.telefono,
    tipologia = EXCLUDED.tipologia,
    provincia = EXCLUDED.provincia,
    data_adesione = EXCLUDED.data_adesione,
    potenza_contrattuale_kw = EXCLUDED.potenza_contrattuale_kw;
