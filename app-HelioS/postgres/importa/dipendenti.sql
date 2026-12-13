-- Legge data/anagrafica-dipendenti.csv. Lo stesso id_dipendente aggiorna la riga esistente.
\set ON_ERROR_STOP on
-- La tabella temporanea segue le colonne della tabella: il CSV deve avere le stesse intestazioni
CREATE TEMP TABLE ingresso_dipendenti (LIKE anagrafica.dipendenti) ON COMMIT DROP;
\copy ingresso_dipendenti FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO anagrafica.dipendenti (id_dipendente, nome, cognome, sesso, data_nascita, comune_nascita,
    codice_fiscale, indirizzo, cap, comune, provincia, email, telefono, ruolo, data_assunzione, attivo)
SELECT * FROM ingresso_dipendenti
ON CONFLICT (id_dipendente) DO UPDATE SET
    nome = EXCLUDED.nome,
    cognome = EXCLUDED.cognome,
    sesso = EXCLUDED.sesso,
    data_nascita = EXCLUDED.data_nascita,
    comune_nascita = EXCLUDED.comune_nascita,
    codice_fiscale = EXCLUDED.codice_fiscale,
    indirizzo = EXCLUDED.indirizzo,
    cap = EXCLUDED.cap,
    comune = EXCLUDED.comune,
    provincia = EXCLUDED.provincia,
    email = EXCLUDED.email,
    telefono = EXCLUDED.telefono,
    ruolo = EXCLUDED.ruolo,
    data_assunzione = EXCLUDED.data_assunzione,
    attivo = EXCLUDED.attivo;
