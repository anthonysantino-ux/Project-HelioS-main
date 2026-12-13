-- Anagrafica: cabine, configurazioni, impianti, inverter, soci, POD e dipendenti.
-- Le chiavi esterne tengono coerenti i legami tra le tabelle, i CHECK bloccano valori impossibili.

CREATE TABLE anagrafica.cabine_primarie (
    id_cabina_primaria text PRIMARY KEY,
    id_cer text NOT NULL
);

CREATE TABLE anagrafica.configurazioni (
    id_configurazione text PRIMARY KEY,
    id_cabina_primaria text NOT NULL REFERENCES anagrafica.cabine_primarie
);

CREATE TABLE anagrafica.impianti (
    id_impianto text PRIMARY KEY,
    id_configurazione text NOT NULL REFERENCES anagrafica.configurazioni,
    nome text NOT NULL,
    provincia text NOT NULL,
    potenza_kwp numeric NOT NULL CHECK (potenza_kwp > 0),
    performance_ratio numeric NOT NULL CHECK (performance_ratio > 0 AND performance_ratio <= 1),
    data_attivazione date NOT NULL
);

-- Ogni inverter appartiene a un impianto
CREATE TABLE anagrafica.inverter (
    id_inverter text PRIMARY KEY,
    id_impianto text NOT NULL REFERENCES anagrafica.impianti,
    potenza_dc_kwp numeric NOT NULL CHECK (potenza_dc_kwp > 0),
    potenza_ac_nominale_kw numeric NOT NULL CHECK (potenza_ac_nominale_kw > 0)
);

CREATE TABLE anagrafica.soci (
    id_socio text PRIMARY KEY,
    nome text NOT NULL,
    cognome text NOT NULL,
    denominazione text NOT NULL,
    email text NOT NULL UNIQUE,
    telefono text NOT NULL,
    tipologia text NOT NULL CHECK (tipologia IN ('famiglia', 'impresa', 'ente')),
    provincia text NOT NULL,
    data_adesione date NOT NULL,
    potenza_contrattuale_kw numeric NOT NULL CHECK (potenza_contrattuale_kw > 0),
    -- L'IBAN non viene importato dai CSV dei soci
    iban text NULL
);

-- POD: punto di prelievo o immissione. Il producer è sempre legato a un impianto, gli altri no.
CREATE TABLE anagrafica.pod (
    pod text PRIMARY KEY,
    ruolo text NOT NULL CHECK (ruolo IN ('consumer', 'prosumer', 'producer')),
    id_configurazione text NOT NULL REFERENCES anagrafica.configurazioni,
    id_impianto text NULL REFERENCES anagrafica.impianti,
    potenza_fv_kwp numeric NOT NULL DEFAULT 0 CHECK (potenza_fv_kwp >= 0),
    CHECK ((ruolo = 'producer') = (id_impianto IS NOT NULL))
);

-- Storico: un POD può cambiare socio nel tempo.
-- EXCLUDE impedisce che due periodi dello stesso POD si sovrappongano (richiede btree_gist).
CREATE TABLE anagrafica.pod_soci (
    pod text NOT NULL REFERENCES anagrafica.pod,
    id_socio text NOT NULL REFERENCES anagrafica.soci,
    valido_dal date NOT NULL,
    valido_al date NULL,
    PRIMARY KEY (pod, valido_dal),
    CHECK (valido_al IS NULL OR valido_al > valido_dal),
    EXCLUDE USING gist (pod WITH =, daterange(valido_dal, valido_al) WITH &&)
);

-- Dipendenti: dati personali, visibili solo al portale interno
CREATE TABLE anagrafica.dipendenti (
    id_dipendente text PRIMARY KEY,
    nome text NOT NULL,
    cognome text NOT NULL,
    sesso char(1) CHECK (sesso IN ('M', 'F')),
    data_nascita date NOT NULL,
    comune_nascita text NOT NULL,
    codice_fiscale char(16) NOT NULL UNIQUE,
    indirizzo text NOT NULL,
    cap text NOT NULL,
    comune text NOT NULL,
    provincia text NOT NULL,
    email text NOT NULL UNIQUE,
    telefono text NOT NULL,
    ruolo text NOT NULL CHECK (ruolo IN ('impiegato', 'commerciale', 'finanziario')),
    data_assunzione date NOT NULL CHECK (data_assunzione > data_nascita),
    attivo boolean NOT NULL DEFAULT true
);
