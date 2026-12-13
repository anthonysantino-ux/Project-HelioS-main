"""Crea lo storico sintetico dei mesi precedenti il lancio, senza avviare container o collegarsi al database.

Lo storico termina nel quarto d'ora corrente (UTC) e copre i mesi (default 12) che lo precedono.

1. Legge Excel e configurazione dei generatori, riusandone i profili energetici.
2. Calcola consumi e produzione ogni 15 minuti per tutto il periodo.
3. Salva le misure in un archivio SQL compresso; le anagrafiche hanno uno script separato.
4. Prepara gli stati da cui i due generatori potranno continuare senza azzerarsi.

L'archivio si importa con psql. Non sostituisce righe già presenti nel database.
"""

import argparse
import calendar
import csv
import gzip
import hashlib
import json
import shutil
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

# Riutilizzare le formule evita differenze fra storico e misure in arrivo.
RADICE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RADICE / "modulo-ext-consumi-produzione"))
from comune import campioni, carica_dati, inizio_quarto_corrente, potenza_impianto, timestamp
from pod.generatore import crea_pod, misura_scambi


# Colonne nell'ordine del contratto: le tabelle temporanee e gli INSERT le usano in modo esplicito.
COLONNE = {
    "misure_inverter": (
        ("id_inverter", "text"), ("inizio", "timestamptz"), ("fine", "timestamptz"),
        ("id_impianto", "text"), ("potenza_ac_w", "numeric"),
        ("energia_ac_totale_wh", "numeric"), ("energia_ac_intervallo_wh", "numeric"),
    ),
    "misure_pod": (
        ("pod", "text"), ("inizio", "timestamptz"), ("fine", "timestamptz"),
        ("id_cer", "text"), ("id_cabina_primaria", "text"),
        ("prelievo_kwh", "numeric"), ("immissione_kwh", "numeric"),
        ("prelievo_totale_kwh", "numeric"), ("immissione_totale_kwh", "numeric"),
    ),
}
TABELLE = tuple(COLONNE)


def mesi_prima(istante, mesi):
    # Sottraiamo mesi di calendario, adattando il giorno per febbraio.
    numero = istante.year * 12 + istante.month - 1 - mesi
    anno, mese = divmod(numero, 12)
    mese += 1
    giorno = min(istante.day, calendar.monthrange(anno, mese)[1])
    return istante.replace(year=anno, month=mese, day=giorno)


def scrivi_json(percorso, dati):
    percorso.write_text(json.dumps(dati, indent=2, ensure_ascii=False), encoding="utf-8")


def impacchetta(cartella):
    # COPY carica velocemente i CSV; le tabelle temporanee rendono l'importazione
    # ripetibile. La transazione impedisce di lasciare uno storico caricato a metà.
    with gzip.open(cartella / "storico.sql.gz", "wt", encoding="utf-8", newline="\n") as archivio:
        archivio.write("\\set ON_ERROR_STOP on\nBEGIN;\n")
        for tabella in TABELLE:
            colonne = COLONNE[tabella]
            elenco = ", ".join(nome for nome, _ in colonne)
            definizione = ", ".join(f"{nome} {tipo}" for nome, tipo in colonne)
            archivio.write(f"CREATE TEMP TABLE seed_{tabella} ({definizione}) ON COMMIT DROP;\n")
            archivio.write(f"COPY seed_{tabella} ({elenco}) FROM STDIN WITH (FORMAT csv);\n")
            with (cartella / f"{tabella}.csv").open(encoding="utf-8") as file:
                shutil.copyfileobj(file, archivio)
            archivio.write("\\.\n")
            archivio.write(f"INSERT INTO misure.{tabella} ({elenco}) SELECT {elenco} "
                           f"FROM seed_{tabella} ON CONFLICT DO NOTHING;\n")
            (cartella / f"{tabella}.csv").unlink()
        archivio.write("COMMIT;\n")


def genera(cartella, config, impianti, soci, inizio, fine):
    punti = crea_pod(impianti, soci, config)
    impianti_per_id = {r["id_impianto"]: r for r in impianti}
    soci_per_id = {r["id_socio"]: r for r in soci}
    stati = {
        "impianti": {"fine": timestamp(fine), "contatori": {}},
        "pod": {"fine": timestamp(fine), "contatori": {}},
    }
    conteggi = dict.fromkeys(TABELLE, 0)
    file = {nome: (cartella / f"{nome}.csv").open("w", newline="", encoding="utf-8")
            for nome in TABELLE}
    scrittori = {nome: csv.writer(f, lineterminator="\n") for nome, f in file.items()}

    def riga(tabella, valori):
        scrittori[tabella].writerow(valori)
        conteggi[tabella] += 1

    try:
        istante = inizio
        mese_stampato = None
        while istante < fine:
            if istante.month != mese_stampato:
                print(f"Generazione {istante:%Y-%m}...", flush=True)
                mese_stampato = istante.month
            termine = istante + timedelta(seconds=config["passo_secondi"])

            for impianto in impianti:
                codice = impianto["id_impianto"]
                numero = config["inverter_per_impianto"][codice]
                # I profili integrano W × ore: il risultato è energia in Wh.
                energia = sum(potenza_impianto(t, impianto, config) * ore
                              for t, ore in campioni(istante, termine)) / numero
                potenza_finale = potenza_impianto(termine, impianto, config) / numero
                for indice in range(1, numero + 1):
                    inverter = f"{codice}-INV{indice:02d}"
                    totale = stati["impianti"]["contatori"].get(inverter, 0.0) + energia
                    stati["impianti"]["contatori"][inverter] = totale
                    riga("misure_inverter", [inverter, timestamp(istante), timestamp(termine), codice,
                         round(potenza_finale, 2), round(totale, 3), round(energia, 3)])

            for punto in punti:
                prelievo, immissione = misura_scambi(
                    punto, istante, termine, impianti_per_id, soci_per_id, config)
                totali = stati["pod"]["contatori"].setdefault(
                    punto["pod"], {"prelievo": 0.0, "immissione": 0.0})
                totali["prelievo"] += prelievo
                totali["immissione"] += immissione
                riga("misure_pod", [punto["pod"], timestamp(istante), timestamp(termine),
                     punto["id_cer"], punto["id_cabina_primaria"], round(prelievo, 6),
                     round(immissione, 6), round(totali["prelievo"], 6), round(totali["immissione"], 6)])
            istante = termine
    finally:
        for f in file.values():
            f.close()

    for nome, stato in stati.items():
        scrivi_json(cartella / f"stato-{nome}.json", stato)
    scrivi_json(cartella / "manifesto.json", {
        "origine": "sintetica", "inizio": timestamp(inizio), "fine": timestamp(fine),
        "passo_secondi": config["passo_secondi"],
        "righe": conteggi, "configurazione": config,
        "dataset_sha256": hashlib.sha256((RADICE / "data/Buby_Green_Dataset_Completo.xlsx").read_bytes()).hexdigest(),
    })
    impacchetta(cartella)
    return conteggi


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mesi", type=int, default=12)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "output")
    args = parser.parse_args()
    if not 1 <= args.mesi <= 36:
        parser.error("Usare da 1 a 36 mesi")
    if args.output.exists():
        parser.error("La cartella di output esiste già: scegliere un percorso nuovo")
    config, impianti, soci = carica_dati(RADICE / "data/Buby_Green_Dataset_Completo.xlsx")
    fine = inizio_quarto_corrente(config["passo_secondi"])
    if config["passo_secondi"] != 900 or config["prosumer_kwp"]:
        parser.error("Questo scenario richiede misure ogni 900 secondi (15 minuti) e nessun prosumer")
    inizio = mesi_prima(fine, args.mesi)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Il risultato compare solo a lavoro finito; un errore non lascia un seed parziale.
    with tempfile.TemporaryDirectory(prefix=".storico-", dir=args.output.parent) as temporanea:
        cartella = Path(temporanea)
        conteggi = genera(cartella, config, impianti, soci, inizio, fine)
        cartella.rename(args.output)
    print(f"Creato {args.output / 'storico.sql.gz'}", flush=True)
    print(json.dumps(conteggi, indent=2), flush=True)


if __name__ == "__main__":
    main()
