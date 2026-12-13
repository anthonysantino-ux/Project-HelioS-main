"""Crea i rimborsi mensili dei soci dai rendiconti CER e li verifica con le bollette.

Richiede che rendiconti.py e bollette.py abbiano già creato i loro CSV in data/.
Il beneficio stimato dei rendiconti è già la quota dei soci (statuto art. 7): qui si somma per socio e mese.
Un mese entra solo se è chiuso alla fine dello storico e il suo rimborso è già stato pagato.
"""

import csv
import json
import sys
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / "data"
ARCHIVI = RADICE / "script-genera-dataset/output"
FUSO_ITALIA = ZoneInfo("Europe/Rome")
# Buby paga il rimborso del mese precedente il 10 del mese (statuto art. 8 c.2).
GIORNO_PAGAMENTO = 10
# Il conguaglio arriva dagli incassi GSE (statuto art. 8 c.3): finché i valori GSE non sono
# disponibili resta a zero.
CONGUAGLIO_EUR = Decimal("0.00")
# Gli importi hanno due decimali (centesimi di euro), i kWh tre.
CENTESIMO = Decimal("0.01")
MILLESIMO_KWH = Decimal("0.001")
# Numero massimo di incoerenze stampate prima di interrompere lo script.
MAX_INCOERENZE_STAMPATE = 10
INTESTAZIONE = ["id_socio", "mese", "condivisa_attribuita_kwh", "importo_stimato_eur",
                "conguaglio_eur", "importo_pagato_eur", "pagato_il"]


def arrotonda(valore, passo):
    return valore.quantize(passo, rounding=ROUND_HALF_UP)


def mese(inizio, distanza):
    anno, indice = divmod(inizio.month - 1 + distanza, 12)
    return date(inizio.year + anno, indice + 1, 1)


def inizio_mese_italiano(primo_giorno):
    # Il mese inizia a mezzanotte del primo giorno, in ora italiana.
    return datetime(primo_giorno.year, primo_giorno.month, 1, tzinfo=FUSO_ITALIA)


def data_pagamento(primo_giorno):
    # Il rimborso di un mese si paga il GIORNO_PAGAMENTO del mese successivo.
    return mese(primo_giorno, 1).replace(day=GIORNO_PAGAMENTO)


def leggi_rendiconti():
    # Somma i POD di ogni socio per mese: (socio, "YYYY-MM") -> kWh prelevati, kWh condivisi e beneficio.
    totali = {}
    with (DATI / "rendiconti-buby-mensili.csv").open(encoding="utf-8", newline="") as file:
        for riga in csv.DictReader(file):
            totale = totali.setdefault((riga["id_socio"], riga["mese"]), {
                "prelievo_kwh": Decimal("0"),
                "condivisa_kwh": Decimal("0"),
                "beneficio_eur": Decimal("0"),
            })
            totale["prelievo_kwh"] += Decimal(riga["prelievo_kwh"])
            totale["condivisa_kwh"] += Decimal(riga["condivisa_attribuita_kwh"])
            totale["beneficio_eur"] += Decimal(riga["beneficio_stimato_eur"])
    return totali


def mesi_chiusi(periodi, fine_storico):
    # Un mese è chiuso se il primo giorno del mese successivo, a mezzanotte ora italiana,
    # cade prima della fine dello storico. Un mese ancora in corso non si rimborsa.
    # Il rimborso va pagato entro la fine dello storico: un pagamento futuro resta fuori.
    data_fine = fine_storico.astimezone(FUSO_ITALIA).date()
    chiusi = []
    for periodo in periodi:
        primo = date.fromisoformat(f"{periodo}-01")
        if inizio_mese_italiano(mese(primo, 1)) <= fine_storico and data_pagamento(primo) <= data_fine:
            chiusi.append(periodo)
    return chiusi


def crea_rimborsi(rendiconti, chiusi):
    # Un rimborso per socio e mese chiuso: energia condivisa e importo stimato, con data di pagamento.
    rimborsi = {}
    for (socio, periodo), totale in rendiconti.items():
        if periodo not in chiusi:
            continue
        primo = date.fromisoformat(f"{periodo}-01")
        rimborsi[(socio, periodo)] = {
            "condivisa_attribuita_kwh": arrotonda(totale["condivisa_kwh"], MILLESIMO_KWH),
            "importo_stimato_eur": arrotonda(totale["beneficio_eur"], CENTESIMO),
            "pagato_il": data_pagamento(primo),
        }
    return rimborsi


def leggi_bollette():
    # Per ogni socio: lista di coppie (id bolletta, documento decodificato).
    bollette = {}
    with (DATI / "bollette-soci-trimestrali.csv").open(encoding="utf-8", newline="") as file:
        for riga in csv.DictReader(file):
            bollette.setdefault(riga["id_socio"], []).append((riga["id"], json.loads(riga["bolletta"])))
    return bollette


def chiavi_vietate(documento):
    # Lo statuto (art. 7 c.6) non ammette crediti o rimborsi nella bolletta del socio.
    chiavi = list(documento)
    for mese_bolletta in documento["mesi"]:
        chiavi.extend(mese_bolletta)
    return [chiave for chiave in chiavi if "rimborso" in chiave.lower() or "credito" in chiave.lower()]


def verifica_bollette(bollette, rendiconti, rimborsi):
    # Confronta ogni mese di ogni bolletta con il rimborso e i rendiconti del socio.
    # Se trova incoerenze interrompe lo script; altrimenti restituisce i totali per il riepilogo.
    incoerenze = []
    soci_rimborsi = {socio for socio, _ in rimborsi}
    if set(bollette) != soci_rimborsi:
        incoerenze.append("i soci presenti nelle bollette non coincidono con quelli dei rimborsi")
    confronti = 0
    rimborso_fatturato = Decimal("0")
    energia_fatturata = Decimal("0")
    for socio in sorted(bollette):
        for id_bolletta, documento in bollette[socio]:
            vietate = chiavi_vietate(documento)
            if vietate:
                incoerenze.append(f"bolletta {id_bolletta}: chiavi vietate {', '.join(vietate)}")
            for mese_bolletta in documento["mesi"]:
                periodo = mese_bolletta["periodo"]
                etichetta = f"socio {socio}, mese {periodo} (bolletta {id_bolletta})"
                confronti += 1
                rimborso = rimborsi.get((socio, periodo))
                if rimborso is None:
                    incoerenze.append(f"{etichetta}: manca il rimborso del mese")
                    continue
                consumo = Decimal(str(mese_bolletta["consumo_fatturato_kwh"]))
                energia = Decimal(str(mese_bolletta["importo_energia_eur"]))
                prelievo = arrotonda(rendiconti[(socio, periodo)]["prelievo_kwh"], MILLESIMO_KWH)
                condivisa = rimborso["condivisa_attribuita_kwh"]
                stimato = rimborso["importo_stimato_eur"]
                if prelievo != consumo:
                    incoerenze.append(f"{etichetta}: prelievi dei rendiconti {prelievo} kWh, "
                                      f"consumo in bolletta {consumo} kWh")
                if condivisa > consumo:
                    incoerenze.append(f"{etichetta}: energia condivisa {condivisa} kWh oltre il "
                                      f"consumo fatturato {consumo} kWh")
                if stimato >= energia:
                    incoerenze.append(f"{etichetta}: rimborso {stimato} EUR non inferiore "
                                      f"all'energia in bolletta {energia} EUR")
                rimborso_fatturato += stimato
                energia_fatturata += energia
    if incoerenze:
        sys.exit(f"Verifica bollette fallita: {len(incoerenze)} incoerenze.\n"
                 + "\n".join(incoerenze[:MAX_INCOERENZE_STAMPATE]))
    return confronti, rimborso_fatturato, energia_fatturata


def scrivi_csv(rimborsi, percorso):
    with percorso.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(INTESTAZIONE)
        for (socio, periodo) in sorted(rimborsi):
            riga = rimborsi[(socio, periodo)]
            stimato = riga["importo_stimato_eur"]
            pagato = arrotonda(stimato + CONGUAGLIO_EUR, CENTESIMO)
            writer.writerow([socio, periodo,
                             f"{riga['condivisa_attribuita_kwh']:.3f}",
                             f"{stimato:.2f}",
                             f"{CONGUAGLIO_EUR:.2f}",
                             f"{pagato:.2f}",
                             riga["pagato_il"].isoformat()])


def main():
    manifesto = json.loads((ARCHIVI / "manifesto.json").read_text())
    fine_storico = datetime.fromisoformat(manifesto["fine"])
    rendiconti = leggi_rendiconti()
    periodi = sorted({periodo for _, periodo in rendiconti})
    chiusi = mesi_chiusi(periodi, fine_storico)
    if not chiusi:
        sys.exit("Nessun mese chiuso e pagato alla fine dello storico: nessun rimborso da creare.")
    rimborsi = crea_rimborsi(rendiconti, chiusi)
    confronti, rimborso_fatturato, energia_fatturata = verifica_bollette(
        leggi_bollette(), rendiconti, rimborsi)
    soci = {socio for socio, _ in rimborsi}
    with TemporaryDirectory(dir=DATI) as tmp:
        percorso = Path(tmp) / "rimborsi-soci-mensili.csv"
        scrivi_csv(rimborsi, percorso)
        percorso.replace(DATI / percorso.name)
    percentuale = arrotonda(rimborso_fatturato / energia_fatturata * 100, Decimal("0.1"))
    mesi = sorted(chiusi)
    print(f"Creati {len(rimborsi)} rimborsi per {len(soci)} soci in {len(mesi)} mesi "
          f"({mesi[0]} … {mesi[-1]}). "
          f"Verifica bollette: {confronti} mesi-socio confrontati, nessuna incoerenza. "
          f"Rimborsi nei mesi fatturati: {rimborso_fatturato:.2f} € su {energia_fatturata:.2f} € "
          f"di energia in bolletta ({percentuale:.1f} %).")


if __name__ == "__main__":
    main()
