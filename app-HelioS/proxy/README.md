# Proxy dei due portali

Nginx serve Angular e inoltra le chiamate gRPC-Web dei due portali al middleware ASP.NET Core. [Contratto RPC](../../proto/contratto-proto.md)

| Portale | Indirizzo locale | Servizio RPC pubblico |
| --- | --- | --- |
| Soci | http://localhost:4211 | `/helios.v1.PortaleSociService/` |
| Interno | http://localhost:4200 | `/helios.v1.PortaleInternoService/` |

Dalla radice eseguire `docker compose -f app-HelioS/compose.yaml up -d --build proxy python-dai`. Per usare i nomi locali nel browser, aggiungere al file hosts la riga `127.0.0.1 soci.helios.test interno.helios.test`.
