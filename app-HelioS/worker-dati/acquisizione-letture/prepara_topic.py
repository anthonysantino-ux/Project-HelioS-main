"""Prepara i topic delle misure prima di avviare il consumer."""

from confluent_kafka import KafkaError, KafkaException
from confluent_kafka.admin import AdminClient, AlterConfigOpType, ConfigEntry, ConfigResource, NewTopic


TOPIC_IMPIANTI = "helios.impianti.misure.v1"
TOPIC_POD = "helios.pod.misure.v1"
CONFIGURAZIONE = {
    "retention.ms": "86400000",
    "retention.bytes": "134217728",
    "segment.bytes": "16777216",
    "segment.ms": "3600000",
    "message.timestamp.type": "LogAppendTime",
}


def prepara_topic(server):
    admin = AdminClient({"bootstrap.servers": server})
    nomi = (TOPIC_IMPIANTI, TOPIC_POD)
    nuovi = [NewTopic(nome, num_partitions=1, replication_factor=1, config=CONFIGURAZIONE)
             for nome in nomi]
    for esito in admin.create_topics(nuovi).values():
        try:
            esito.result()
        except KafkaException as errore:
            if errore.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
                raise

    risorse = []
    for nome in nomi:
        risorsa = ConfigResource("topic", nome)
        for chiave, valore in CONFIGURAZIONE.items():
            risorsa.add_incremental_config(ConfigEntry(chiave, valore, incremental_operation=AlterConfigOpType.SET))
        risorse.append(risorsa)
    for esito in admin.incremental_alter_configs(risorse).values():
        esito.result()
