"""Esporta consumi e rendiconti mensili dai due archivi creati per PostgreSQL.

I mesi (colonna "mese", formato YYYY-MM) sono mesi di calendario italiani
(fuso Europe/Rome): è il mese che vedono soci e bollette. Le letture restano in UTC.
Il beneficio stimato è il rimborso al socio calcolato secondo lo statuto (art. 7).
"""

import csv
import gzip
from collections import defaultdict
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

RADICE = Path(__file__).resolve().parents[1]
ARCHIVI = RADICE / "script-genera-dataset/output"
DATI = RADICE / "data"
FUSO_ITALIA = ZoneInfo("Europe/Rome")

# Ipotesi didattiche dalla ricerca sul DM CACER, in euro per kWh.
# Da verificare sul testo vigente.
PREZZO_ZONALE_EUR_KWH = 0.120  # Prezzo zonale Nord, ipotizzato fisso.
SOGLIA_INCENTIVO_EUR_KWH = 0.180  # Sotto questo prezzo zonale la tariffa premio cresce.
VALORIZZAZIONE_ARERA_EUR_KWH = 0.008  # Ipotesi sulla valorizzazione ARERA.
MAGGIORAZIONE_NORD_EUR_KWH = 0.010  # Maggiorazione per gli impianti in Piemonte.
# Quota del beneficio che lo statuto (art. 7) destina ai soci.
QUOTA_SOCI = 0.80
# Fasce della tariffa premio: (potenza massima in kWp, tariffa base, tetto), in euro per kWh.
FASCE_TARIFFA_PREMIO = (
    (200, 0.080, 0.120),
    (600, 0.070, 0.110),
    (1000, 0.060, 0.100),
)


def leggi_righe(archivio, tabelle):
    # Nel file SQL ogni blocco COPY contiene le righe CSV di una tabella.
    with gzip.open(ARCHIVI / archivio, "rt", encoding="utf-8") as file:
        for linea in file:
            if linea.startswith("COPY ") and linea.split()[1] in tabelle:
                tabella = linea.split()[1]
                for riga in csv.reader(iter(file.readline, "\\.\n")):
                    yield tabella, riga


def mese_italiano(ora_utc):
    # ora_utc è l'inizio dell'ora in UTC, nel formato "YYYY-MM-DDTHH".
    # Il mese si calcola in ora italiana: la lettura del 31 gennaio alle 23:30 UTC
    # è già del 1 febbraio in Italia. Il fuso italiano differisce da UTC di ore intere,
    # quindi ogni ora UTC cade tutta nello stesso mese italiano.
    istante = datetime.strptime(ora_utc, "%Y-%m-%dT%H").replace(tzinfo=timezone.utc)
    return f"{istante.astimezone(FUSO_ITALIA):%Y-%m}"


def misure_pod():
    tabelle = {"seed_misure_pod"}
    for _, riga in leggi_righe("storico.sql.gz", tabelle):
        # Colonne: pod, inizio, fine, id_cer, id_cabina_primaria, prelievo, immissione.
        # Le letture sono contigue nel tempo, quindi raggruppare per ora funziona.
        yield riga[1][:13], riga[0], float(riga[5]), float(riga[6])


def potenze_impianti_kwp():
    # Il foglio "impianti" dell'Excel riporta la potenza di ogni impianto, da cui dipende la tariffa.
    libro = load_workbook(DATI / "Buby_Green_Dataset_Completo.xlsx", read_only=True, data_only=True)
    try:
        valori = libro["impianti"].values
        intestazione = next(valori)
        return {riga["id_impianto"]: riga["potenza_kwp"]
                for riga in (dict(zip(intestazione, valori_riga)) for valori_riga in valori)}
    finally:
        libro.close()


def tariffa_premio_eur_kwh(potenza_kwp):
    # Sotto la soglia il prezzo zonale integra la tariffa base, fino al tetto della fascia.
    integrazione = max(0, SOGLIA_INCENTIVO_EUR_KWH - PREZZO_ZONALE_EUR_KWH)
    for potenza_massima, base, tetto in FASCE_TARIFFA_PREMIO:
        if potenza_kwp <= potenza_massima:
            return min(base + integrazione, tetto) + MAGGIORAZIONE_NORD_EUR_KWH
    raise ValueError(f"Impianto oltre le fasce della tariffa premio: {potenza_kwp} kWp")


def benefici_per_impianto():
    # Per ogni impianto: tariffa premio più valorizzazione ARERA, in euro per kWh condiviso.
    return {id_impianto: tariffa_premio_eur_kwh(potenza) + VALORIZZAZIONE_ARERA_EUR_KWH
            for id_impianto, potenza in potenze_impianti_kwp().items()}


def riepiloghi(benefici):
    # Dall'archivio delle anagrafiche: POD con configurazione, socio titolare
    # e impianto della configurazione (da cui dipende la tariffa).
    righe = defaultdict(list)
    for tabella, riga in leggi_righe("anagrafiche.sql.gz", {"seed_pod", "seed_pod_soci", "seed_impianti"}):
        righe[tabella].append(riga)
    impianto_di = {riga[1]: riga[0] for riga in righe["seed_impianti"]}
    socio_di = {riga[0]: riga[1] for riga in righe["seed_pod_soci"]}
    punti = {riga[0]: {"ruolo": riga[1], "id_configurazione": riga[2],
                       "id_impianto": impianto_di[riga[2]], "id_socio": socio_di.get(riga[0])}
             for riga in righe["seed_pod"]}
    # Per ogni mese: [prelievo kWh, condivisa attribuita kWh, beneficio lordo in euro].
    mensili = defaultdict(lambda: [0.0, 0.0, 0.0])
    # Lo storico è in ordine di tempo. Basta tenere in memoria un'ora di misure.
    for ora, misure in groupby(misure_pod(), key=lambda misura: misura[0]):
        # Il raggruppamento resta per ora UTC: le ore coincidono con quelle italiane.
        # Il mese no: si ricava dall'ora in fuso italiano, non dalla chiave UTC.
        mese_ora = mese_italiano(ora)
        prelievi = defaultdict(float)
        consumi = defaultdict(float)
        immissioni = defaultdict(float)
        for _, pod, prelievo, immissione in misure:
            punto = punti[pod]
            gruppo = punto["id_configurazione"]
            immissioni[gruppo] += immissione
            if punto["ruolo"] == "consumer":
                prelievi[pod] += prelievo
                consumi[gruppo] += prelievo
        for pod, prelievo in prelievi.items():
            punto = punti[pod]
            gruppo = punto["id_configurazione"]
            # Ripartiamo i kWh condivisi in proporzione al consumo nella stessa ora.
            totale = consumi[gruppo]
            condivisa = min(immissioni[gruppo], totale)
            mese = mensili[mese_ora, punto["id_socio"], pod, gruppo]
            mese[0] += prelievo
            if totale:
                quota = condivisa * prelievo / totale
                mese[1] += quota
                # Il beneficio dipende dall'impianto a cui è collegato il socio.
                mese[2] += quota * benefici[punto["id_impianto"]]
    if not mensili:
        raise ValueError("Lo storico non contiene misure dei soci")
    return mensili


def main():
    mensili = riepiloghi(benefici_per_impianto())
    with TemporaryDirectory(dir=DATI) as cartella:
        consumi = Path(cartella) / "consumi-soci-mensili.csv"
        rendiconti = Path(cartella) / "rendiconti-buby-mensili.csv"
        with consumi.open("w", newline="", encoding="utf-8") as file_c, rendiconti.open(
            "w", newline="", encoding="utf-8"
        ) as file_r:
            c, r = csv.writer(file_c), csv.writer(file_r)
            chiavi = ["mese", "id_socio", "pod", "id_configurazione"]
            c.writerow([*chiavi, "prelievo_kwh"])
            r.writerow([*chiavi, "prelievo_kwh", "condivisa_attribuita_kwh",
                        "quota_condivisa_percento", "beneficio_stimato_eur"])
            for chiave, (prelievo, condivisa, beneficio_lordo) in sorted(mensili.items()):
                base = [*chiave, f"{prelievo:.6f}"]
                percentuale = 100 * condivisa / prelievo if prelievo else 0
                # Il rimborso è la quota dei soci (80%) del beneficio lordo del socio.
                # Ogni ora la condivisa si ripartisce tra i soci in proporzione al loro prelievo:
                # il rimborso equivale quindi a beneficio per i soci × (kWh del socio / kWh totali).
                # L'uguaglianza vale ora per ora; sui mesi il rapporto cambia con le ore, quindi
                # il rimborso è il valore esatto dell'attribuzione oraria, non una semplice percentuale.
                rimborso = beneficio_lordo * QUOTA_SOCI
                c.writerow(base)
                r.writerow([*base, f"{condivisa:.6f}", f"{percentuale:.2f}", f"{rimborso:.2f}"])
        for percorso in (consumi, rendiconti):
            percorso.replace(DATI / percorso.name)
            print(f"Creato data/{percorso.name} con {len(mensili)} righe")


if __name__ == "__main__":
    main()
