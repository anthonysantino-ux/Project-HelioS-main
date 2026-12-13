-- Attivita: segnalazioni dei soci, verbali delle assemblee, comunicazioni ai soci.
-- I dati sono JSONB: la forma minima è garantita dai CHECK.

CREATE TABLE attivita.segnalazioni (
    id text PRIMARY KEY,
    id_socio text NOT NULL REFERENCES anagrafica.soci,
    segnalazione jsonb NOT NULL CHECK (
        jsonb_typeof(segnalazione) = 'object'
        AND coalesce(jsonb_typeof(segnalazione -> 'categoria') = 'string' AND length(segnalazione ->> 'categoria') > 0, false)
        AND coalesce(jsonb_typeof(segnalazione -> 'oggetto') = 'string' AND length(segnalazione ->> 'oggetto') > 0, false)
        AND coalesce(jsonb_typeof(segnalazione -> 'descrizione') = 'string' AND length(segnalazione ->> 'descrizione') > 0, false)
    )
);

CREATE TABLE attivita.verbali_assemblee (
    id_verbale text PRIMARY KEY,
    verbale jsonb NOT NULL CHECK (jsonb_typeof(verbale) = 'object')
);

CREATE TABLE attivita.comunicazione_guasti (
    id_comunicazione text PRIMARY KEY,
    comunicazione jsonb NOT NULL CHECK (jsonb_typeof(comunicazione) = 'object')
);

-- Una riga per ogni socio destinatario di una comunicazione
CREATE TABLE attivita.destinatari_comunicazione_guasti (
    id_comunicazione text NOT NULL REFERENCES attivita.comunicazione_guasti,
    id_socio text NOT NULL REFERENCES anagrafica.soci,
    PRIMARY KEY (id_comunicazione, id_socio)
);
