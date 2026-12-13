"""Legge le misure da Kafka e le salva in PostgreSQL."""

import json
import logging
import os
import signal
from datetime import datetime
from decimal import Decimal

import psycopg
from confluent_kafka import Consumer, KafkaException


from prepara_topic import TOPIC_IMPIANTI, TOPIC_POD

attivo = True


def termina(segnale, frame):
    global attivo
    attivo = False


def testo(valore):
    if not isinstance(valore, str) or not valore.strip():
        raise ValueError("Identificativo vuoto o non testuale")
    return valore


def numero(valore):
    risultato = Decimal(str(valore))
    if not risultato.is_finite() or risultato < 0:
        raise ValueError("La misura deve essere un numero finito non negativo")
    return risultato


def istante(valore):
    risultato = datetime.fromisoformat(valore.replace("Z", "+00:00"))
    if risultato.utcoffset() is None:
        raise ValueError("Il timestamp deve contenere il fuso orario")
    return risultato


def salva_impianto(db, dati):
    # Il messaggio descrive l'intervallo [inizio_intervallo, timestamp): il dato vale alla fine.
    inizio = istante(dati["inizio_intervallo"])
    fine = istante(dati["timestamp"])
    if fine <= inizio:
        raise ValueError("Intervallo inverter non valido")
    db.execute("""
        INSERT INTO misure.misure_inverter
            (id_inverter, inizio, fine, id_impianto, potenza_ac_w,
             energia_ac_totale_wh, energia_ac_intervallo_wh)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        -- Senza colonne dopo ON CONFLICT basta il permesso INSERT: una lettura
        -- già salvata (stessa chiave primaria) viene saltata.
        ON CONFLICT DO NOTHING
    """, (
        testo(dati["id_inverter"]), inizio, fine,
        testo(dati["id_impianto"]), numero(dati["potenza_ac_w"]),
        numero(dati["energia_ac_totale_wh"]), numero(dati["energia_ac_intervallo_wh"]),
    ))


def salva_pod(db, dati):
    dataset = dati["UrbanDataset"]
    if dataset["specification"]["id"]["value"] != "M1ElectricUserDevice-2.0":
        raise ValueError("Modello POD non supportato")
    righe = dataset["values"]["line"]
    if len(righe) != 1:
        raise ValueError("Attesa una lettura POD per messaggio")
    riga = righe[0]
    proprieta = riga["property"]
    valori = {p["name"]: p["val"] for p in proprieta}
    if len(valori) != len(proprieta):
        raise ValueError("Proprietà POD ripetuta")
    inizio = istante(riga["period"]["start_ts"])
    fine = istante(riga["period"]["end_ts"])
    if fine <= inizio:
        raise ValueError("Intervallo POD non valido")
    db.execute("""
        INSERT INTO misure.misure_pod
            (pod, inizio, fine, id_cer, id_cabina_primaria, prelievo_kwh,
             immissione_kwh, prelievo_totale_kwh, immissione_totale_kwh)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """, (
        testo(valori["PODID"]), inizio, fine,
        testo(valori["EnergyCommunityID"]), testo(valori["PrimarySubstationID"]),
        numero(valori["WithdrawnActiveEnergy"]), numero(valori["FeedInActiveEnergy"]),
        numero(valori["WithdrawnActiveEnergyReading"]),
        numero(valori["FeedInActiveEnergyReading"]),
    ))


def acquisisci_letture():
    signal.signal(signal.SIGTERM, termina)
    signal.signal(signal.SIGINT, termina)
    client = Consumer({
        "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
        "group.id": os.getenv("KAFKA_GROUP_ID", "helios-postgresql-v1"),
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "enable.auto.offset.store": False,
    })
    messaggio = None
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
            client.subscribe([TOPIC_IMPIANTI, TOPIC_POD])
            logging.info("Consumer pronto: Kafka → PostgreSQL")
            while attivo:
                messaggio = client.poll(1)
                if messaggio is None:
                    continue
                if messaggio.error():
                    raise KafkaException(messaggio.error())
                dati = json.loads(messaggio.value())
                # Uscendo dal blocco, PostgreSQL conferma tutta la scrittura.
                with db.transaction():
                    if messaggio.topic() == TOPIC_IMPIANTI:
                        salva_impianto(db, dati)
                    elif messaggio.topic() == TOPIC_POD:
                        salva_pod(db, dati)
                    else:
                        raise ValueError("Topic non previsto")
                # Confermiamo a Kafka solo dopo il salvataggio nel database.
                client.commit(message=messaggio, asynchronous=False)
    except Exception:
        posizione = "avvio" if messaggio is None else (
            f"{messaggio.topic()} / {messaggio.partition()} / {messaggio.offset()}"
        )
        logging.exception("Consumer fermato a %s: lettura non confermata", posizione)
        raise
    finally:
        client.close()
