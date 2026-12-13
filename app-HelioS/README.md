# App HelioS

Moduli del Compose [compose.yaml](compose.yaml) (progetto `helios-buby`). Kafka e il servizio `backup` non hanno una cartella propria: il backup è descritto nel README di [postgres](postgres/README.md#backup). Avvio: [guida di primo avvio](../PLEASE_ENTER_HUMAN/primo-avvio.html).

| Modulo | Compito |
| --- | --- |
| [postgres](postgres/README.md) | Database `helios` con TimescaleDB: schemi, ruoli, migrazioni, importazione e backup |
| [worker-dati](worker-dati/README.md) | Riceve le letture da Kafka e le salva in PostgreSQL |
| [python-dai](python-dai/README.md) | Calcola ogni ora le previsioni di consumo e produzione |
| [backend-csharp](backend-csharp/README.md) | API gRPC-Web dei due portali |
| [frontend](frontend/README.md) | Portale soci e portale interno in Angular |
| [proxy](proxy/README.md) | Nginx: serve i portali e inoltra le chiamate al backend |

Fuori da questa cartella: il [contratto RPC](../proto/contratto-proto.md) e i [simulatori di letture](../modulo-ext-consumi-produzione/README.md).
