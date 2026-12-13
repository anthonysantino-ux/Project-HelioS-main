# Dati necessari per le analisi predittive

## Interno

### Consumi

#### Complessivo

- Predizione dei consumi futuri ad un anno espressi come un arrary di oggetti uno per ogni mese, con le seguenti proprietà:
  - `mese`: stringa che rappresenta il mese es.(attuale + 1, attuale + 2, ..., attuale + 12)
  - `consumo`: numero che rappresenta il consumo previsto per quel mese
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del consumo previsto
- Predizione dei consumi futuri ad un mese espressi come un array di oggetti uno per ogni giorno, con le seguenti proprietà:
  - `giorno`: stringa che rappresenta il giorno es.(attuale + 1, attuale + 2, ..., attuale + 30)
  - `consumo`: numero che rappresenta il consumo previsto per quel giorno
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del consumo previsto

- Predizione dei consumi futuri ad una settimana espressi come un array di oggetti uno per ogni ora, con le seguenti proprietà:
  - `ora`: stringa che rappresenta l'ora es.(attuale + 1, attuale + 2, ..., attuale + 24)
  - `consumo`: numero che rappresenta il consumo previsto per quell'ora
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del consumo previsto

#### Per categoria utente

- Predizione dei consumi futuri ad un anno espressi come un arrary di oggetti uno per ogni mese, uno per ogni categoria utente (famiglie, aziende, enti), con le seguenti proprietà:
  - `mese`: stringa che rappresenta il mese es.(attuale + 1, attuale + 2, ..., attuale + 12)
  - `consumo`: numero che rappresenta il consumo previsto per quel mese
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del consumo previsto

- Predizione dei consumi futuri ad un mese espressi come un array di oggetti uno per ogni giorno, uno per ogni categoria utente (famiglie, aziende, enti), con le seguenti proprietà:
  - `giorno`: stringa che rappresenta il giorno es.(attuale + 1, attuale + 2, ..., attuale + 30)
  - `consumo`: numero che rappresenta il consumo previsto per quel giorno
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del consumo previsto

- Predizione dei consumi futuri ad una settimana espressi come un array di oggetti uno per ogni ora, uno per ogni categoria utente (famiglie, aziende, enti), con le seguenti proprietà:
  - `ora`: stringa che rappresenta l'ora es.(attuale + 1, attuale + 2, ..., attuale + 24)
  - `consumo`: numero che rappresenta il consumo previsto per quell'ora
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del consumo previsto

### Produzione

#### Complessiva

- Predizione della produzione futura ad un anno espressi come un arrary di oggetti uno per ogni mese, con le seguenti proprietà:
  - `mese`: stringa che rappresenta il mese es.(attuale + 1, attuale + 2, ..., attuale + 12)
  - `produzione`: numero che rappresenta la produzione prevista per quel mese
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza della produzione prevista
- Predizione della produzione futura ad un mese espressi come un array di oggetti uno per ogni giorno, con le seguenti proprietà:
  - `giorno`: stringa che rappresenta il giorno es.(attuale + 1, attuale + 2, ..., attuale + 30)
  - `produzione`: numero che rappresenta la produzione prevista per quel giorno
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza della produzione prevista
- Predizione della produzione futura ad una settimana espressi come un array di oggetti uno per ogni ora, con le seguenti proprietà:
  - `ora`: stringa che rappresenta l'ora es.(attuale + 1, attuale + 2, ..., attuale + 24)
  - `produzione`: numero che rappresenta la produzione prevista per quell'ora
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza della produzione prevista

#### Per struttura produttiva

- Predizione della produzione futura ad un anno espressi come un arrary di oggetti uno per ogni mese, uno per ogni struttura produttiva, con le seguenti proprietà:
  - `mese`: stringa che rappresenta il mese es.(attuale + 1, attuale + 2, ..., attuale + 12)
  - `produzione`: numero che rappresenta la produzione prevista per quel mese
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza della produzione prevista
- Predizione della produzione futura ad un mese espressi come un array di oggetti uno per ogni giorno, uno per ogni struttura produttiva, con le seguenti proprietà:
  - `giorno`: stringa che rappresenta il giorno es.(attuale + 1, attuale + 2, ..., attuale + 30)
  - `produzione`: numero che rappresenta la produzione prevista per quel giorno
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza della produzione prevista
- Predizione della produzione futura ad una settimana espressi come un array di oggetti uno per ogni ora, uno per ogni struttura produttiva, con le seguenti proprietà:
  - `ora`: stringa che rappresenta l'ora es.(attuale + 1, attuale + 2, ..., attuale + 24)
  - `produzione`: numero che rappresenta la produzione prevista per quell'ora
    - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza della produzione prevista

## Soci

- Predizione del numero di soci futuri ad un anno espressi come un arrary di oggetti uno per ogni mese, con le seguenti proprietà:
  - `mese`: stringa che rappresenta il mese es.(attuale + 1, attuale + 2, ..., attuale + 12)
  - `numero_soci`: numero che rappresenta il numero di soci previsto per quel mese
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del numero di soci previsto
- Predizione del numero di soci futuri ad un mese espressi come un array di oggetti uno per ogni giorno, con le seguenti proprietà:
  - `giorno`: stringa che rappresenta il giorno es.(attuale + 1, attuale + 2, ..., attuale + 30)
  - `numero_soci`: numero che rappresenta il numero di soci previsto per quel giorno
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del numero di soci previsto
- Predizione del numero di soci futuri ad una settimana espressi come un array di oggetti uno per ogni ora, con le seguenti proprietà:
  - `ora`: stringa che rappresenta l'ora es.(attuale + 1, attuale + 2, ..., attuale + 24)
  - `numero_soci`: numero che rappresenta il numero di soci previsto per quell'ora
  - `intervallo_confidenza`: oggetto con le proprietà `min` e `max` che rappresentano l'intervallo di confidenza del numero di soci previsto
