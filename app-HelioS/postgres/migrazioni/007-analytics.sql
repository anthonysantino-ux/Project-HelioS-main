-- Analytics: ultima previsione pubblicata per ogni socio (consumo) o impianto (produzione).
CREATE TABLE analytics.previsioni (
    tipo text NOT NULL CHECK (tipo IN ('consumo', 'produzione')),
    soggetto text NOT NULL,
    mese date NOT NULL CHECK (extract(day FROM mese) = 1),
    energia_kwh numeric NOT NULL CHECK (energia_kwh >= 0 AND energia_kwh < 'Infinity'::numeric),
    -- La quota Buby esiste solo per i consumi e non può superare l'energia prevista
    quota_buby_kwh numeric CHECK (quota_buby_kwh IS NULL OR
        (tipo = 'consumo' AND quota_buby_kwh BETWEEN 0 AND energia_kwh)),
    calcolata_il timestamptz NOT NULL,
    PRIMARY KEY (tipo, soggetto)
);
