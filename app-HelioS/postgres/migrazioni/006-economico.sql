-- Economico: bollette dei soci, rendiconti mensili per POD, rimborsi e incassi GSE.

-- Bolletta trimestrale del socio. Il JSON completo resta in "dettaglio".
CREATE TABLE economico.bollette (
    id text PRIMARY KEY,
    id_socio text NOT NULL REFERENCES anagrafica.soci,
    dal date NOT NULL,
    fine_esclusa date NOT NULL CHECK (fine_esclusa > dal),
    consumo_fatturato_kwh numeric NOT NULL CHECK (consumo_fatturato_kwh >= 0),
    importo_finale_eur numeric NOT NULL CHECK (importo_finale_eur >= 0),
    data_emissione date NOT NULL,
    dettaglio jsonb NOT NULL
);

-- Rendiconto mensile di ogni POD: il mese è sempre il primo giorno del mese
CREATE TABLE economico.rendiconti_mensili (
    mese date NOT NULL CHECK (extract(day FROM mese) = 1),
    id_socio text NOT NULL REFERENCES anagrafica.soci,
    pod text NOT NULL REFERENCES anagrafica.pod,
    id_configurazione text NOT NULL REFERENCES anagrafica.configurazioni,
    prelievo_kwh numeric NOT NULL CHECK (prelievo_kwh >= 0),
    -- La quota condivisa non può superare ciò che il POD ha prelevato
    condivisa_attribuita_kwh numeric NOT NULL CHECK (condivisa_attribuita_kwh BETWEEN 0 AND prelievo_kwh),
    quota_condivisa_percento numeric NOT NULL CHECK (quota_condivisa_percento BETWEEN 0 AND 100),
    beneficio_stimato_eur numeric NOT NULL CHECK (beneficio_stimato_eur >= 0),
    PRIMARY KEY (pod, mese)
);

-- Rimborso mensile del socio. L'identità è generata dal database.
CREATE TABLE economico.rimborsi (
    id_rimborso bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_socio text NOT NULL REFERENCES anagrafica.soci,
    mese date NOT NULL CHECK (extract(day FROM mese) = 1),
    condivisa_attribuita_kwh numeric NOT NULL CHECK (condivisa_attribuita_kwh >= 0),
    importo_stimato_eur numeric NOT NULL CHECK (importo_stimato_eur >= 0),
    conguaglio_eur numeric NOT NULL DEFAULT 0,
    importo_pagato_eur numeric NULL,
    pagato_il date NULL,
    UNIQUE (id_socio, mese),
    -- Data e importo del pagamento vanno sempre insieme
    CHECK ((pagato_il IS NULL) = (importo_pagato_eur IS NULL)),
    -- Ciò che è stato pagato deve coincidere con stima più conguaglio
    CHECK (importo_pagato_eur IS NULL OR importo_pagato_eur = importo_stimato_eur + conguaglio_eur)
);

-- Incassi GSE per configurazione (vuota nella demo)
CREATE TABLE economico.incassi_gse (
    mese date NOT NULL CHECK (extract(day FROM mese) = 1),
    id_configurazione text NOT NULL REFERENCES anagrafica.configurazioni,
    condivisa_gse_kwh numeric NOT NULL CHECK (condivisa_gse_kwh >= 0),
    tariffa_premio_eur numeric NOT NULL CHECK (tariffa_premio_eur >= 0),
    valorizzazione_eur numeric NOT NULL CHECK (valorizzazione_eur >= 0),
    incassato_il date NULL,
    PRIMARY KEY (mese, id_configurazione)
);
