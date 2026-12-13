"""Stima di base per il mese successivo, da rendiconti e produzione oraria."""

from calendar import monthrange
from datetime import timedelta
from itertools import groupby, islice
from statistics import mean

import psycopg

CONSUMI = """
    SELECT id_socio, mese, sum(prelievo_kwh), sum(condivisa_attribuita_kwh)
    FROM economico.rendiconti_mensili
    WHERE mese < %s
    GROUP BY id_socio, mese ORDER BY id_socio, mese DESC
"""
PRODUZIONE = """
    WITH giorni_inverter AS (
        SELECT id_impianto, id_inverter, (ora AT TIME ZONE 'UTC')::date AS giorno,
               sum(energia_wh) / 1000 AS kwh, count(*) AS ore
        FROM misure.inverter_ora
        WHERE ora < %s
        GROUP BY 1, 2, 3
    ), impianti AS (
        SELECT id_impianto, count(DISTINCT id_inverter) AS inverter
        FROM giorni_inverter GROUP BY id_impianto
    )
    SELECT id_impianto, giorno, sum(kwh)
    FROM giorni_inverter JOIN impianti USING (id_impianto)
    GROUP BY id_impianto, giorno, inverter
    HAVING count(*) = inverter AND min(ore) = 24
    ORDER BY id_impianto, giorno DESC
"""
SALVA = """
    INSERT INTO analytics.previsioni (tipo, soggetto, mese, energia_kwh, quota_buby_kwh, calcolata_il)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (tipo, soggetto) DO UPDATE SET
        mese = excluded.mese, energia_kwh = excluded.energia_kwh,
        quota_buby_kwh = excluded.quota_buby_kwh, calcolata_il = excluded.calcolata_il
"""


def aggiorna():
    with psycopg.connect(connect_timeout=5) as db, db.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        cur.execute("SET LOCAL TIME ZONE 'UTC'")
        cur.execute("SELECT CURRENT_TIMESTAMP")
        istante, = cur.fetchone()
        corrente = istante.date().replace(day=1)
        mese = (corrente + timedelta(days=32)).replace(day=1)
        giorni = monthrange(mese.year, mese.month)[1]
        risultati = []
        cur.execute(CONSUMI, (corrente,))
        for socio, righe in groupby(cur, key=lambda r: r[0]):
            recenti = list(islice(righe, 3))
            risultati.append(('consumo', socio, mese, mean(r[2] for r in recenti),
                              mean(r[3] for r in recenti), istante))
        cur.execute(PRODUZIONE, (istante.date(),))
        for impianto, righe in groupby(cur, key=lambda r: r[0]):
            recenti = list(islice(righe, 30))
            risultati.append(('produzione', impianto, mese, mean(r[2] for r in recenti) * giorni,
                              None, istante))
        cur.executemany(SALVA, risultati)
    return len(risultati)
