-- Viste normali: non occupano spazio, leggono sempre i dati aggiornati.

-- Energia condivisa per configurazione e ora: è il minimo tra energia immessa e prelevata
CREATE VIEW misure.energia_condivisa_oraria AS
SELECT p.id_configurazione,
       o.ora,
       sum(o.immissione_kwh) AS immessa_kwh,
       sum(o.prelievo_kwh) AS prelevata_kwh,
       least(sum(o.immissione_kwh), sum(o.prelievo_kwh)) AS condivisa_kwh
FROM misure.pod_ora o
JOIN anagrafica.pod p ON p.pod = o.pod
GROUP BY p.id_configurazione, o.ora;

-- Controllo qualità: misure che non tornano con l'anagrafica
CREATE VIEW misure.controllo_misure AS
-- POD con misure ma assenti in anagrafica
SELECT 'pod'::text AS sorgente,
       g.pod AS codice,
       'POD non presente in anagrafica'::text AS problema,
       min(g.giorno) AS prima_lettura,
       max(g.giorno) AS ultima_lettura
FROM misure.pod_giorno g
WHERE NOT EXISTS (SELECT 1 FROM anagrafica.pod p WHERE p.pod = g.pod)
GROUP BY g.pod
UNION ALL
-- POD collegato a una cabina diversa da quella della sua configurazione
SELECT 'pod',
       g.pod,
       'cabina primaria diversa da quella della configurazione',
       min(g.giorno),
       max(g.giorno)
FROM misure.pod_giorno g
JOIN anagrafica.pod p ON p.pod = g.pod
JOIN anagrafica.configurazioni c ON c.id_configurazione = p.id_configurazione
WHERE g.id_cabina_primaria <> c.id_cabina_primaria
GROUP BY g.pod
UNION ALL
-- Inverter con misure ma assenti in anagrafica
SELECT 'inverter',
       g.id_inverter,
       'inverter non presente in anagrafica',
       min(g.giorno),
       max(g.giorno)
FROM misure.inverter_giorno g
WHERE NOT EXISTS (SELECT 1 FROM anagrafica.inverter i WHERE i.id_inverter = g.id_inverter)
GROUP BY g.id_inverter
UNION ALL
-- Inverter collegato a un impianto diverso da quello dell'anagrafica
SELECT 'inverter',
       g.id_inverter,
       'impianto diverso da quello dell''anagrafica',
       min(g.giorno),
       max(g.giorno)
FROM misure.inverter_giorno g
JOIN anagrafica.inverter i ON i.id_inverter = g.id_inverter
WHERE g.id_impianto <> i.id_impianto
GROUP BY g.id_inverter;

-- Consumi mensili dei soci, letti dai rendiconti
CREATE VIEW economico.consumi_soci_mensili AS
SELECT mese, id_socio, pod, id_configurazione, prelievo_kwh
FROM economico.rendiconti_mensili;
