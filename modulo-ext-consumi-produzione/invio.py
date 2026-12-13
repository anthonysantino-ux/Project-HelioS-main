"""Pubblica le letture simulate su Kafka."""

import json
import os
from functools import lru_cache

from confluent_kafka import Producer


@lru_cache(maxsize=1)
def producer():
    return Producer({
        "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
        "enable.idempotence": True,
        "compression.type": "zstd",
        "delivery.timeout.ms": 30000,
    })


def invia_misure(nome, messaggi):
    client = producer()
    errori = []

    def conferma(errore, messaggio):
        if errore:
            errori.append(str(errore))

    for dati in messaggi:
        if nome == "impianti":
            chiave = dati["id_inverter"]
        else:
            proprieta = dati["UrbanDataset"]["values"]["line"][0]["property"]
            chiave = next(p["val"] for p in proprieta if p["name"] == "PODID")
        client.produce(
            f"helios.{nome}.misure.v1", key=chiave,
            value=json.dumps(dati, ensure_ascii=False, allow_nan=False),
            on_delivery=conferma,
        )
        client.poll(0)

    # Lo stato del generatore avanza solo se Kafka conferma tutto il gruppo.
    rimasti = client.flush(40)
    if rimasti or errori:
        raise RuntimeError(f"Invio Kafka incompleto: {rimasti} in attesa; {errori}")
