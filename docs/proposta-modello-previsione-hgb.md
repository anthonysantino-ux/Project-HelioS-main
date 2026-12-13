# Proposta Tecnica: Modello di Previsione con `HistGradientBoostingRegressor`

> **Stato documento:** Bozza / **Proposta** per il team Data Model (DAI)  
> **Obiettivo:** Definire una proposta condivisa di architettura, pipeline di training e contratto dati per alimentare i grafici di previsione (consumi, produzione fotovoltaica e costi) della piattaforma HelioS / Buby, sostituendo gli attuali dati demo del frontend.

---

## 1. Contesto e obiettivi dei grafici

Il frontend Angular dispone già del componente unificato [`GraficoPrevisione`](../app-HelioS/frontend/src/previsione-consumi/previsione-consumi.ts), utilizzato sia nel **Portale Interno (Buby)** sia nel **Portale Soci**:

| Area | Grafico | Metrica | Livello di aggregazione |
| :--- | :--- | :--- | :--- |
| Portale Interno | Consumi della comunità | `consumi` (kWh / MWh) | Totale CER |
| Portale Interno | Consumi per categoria | `consumi` (kWh / MWh) | Per categoria (`Famiglie`, `Aziende`, `Enti`) |
| Portale Interno | Produzione totale | `produzione` (kWh / MWh) | Totale impianti CER |
| Portale Interno | Produzione per impianto | `produzione` (kWh / MWh) | Per singolo impianto (`IMP01`, `IMP02`, …) |
| Portale Soci | Consumi | `consumi` (kWh) | Singolo socio / POD |
| Portale Soci | Costi della componente energia | `costi` (€) | Singolo socio / POD |

Ogni grafico mostra una serie continua divisa in **storico** (a sinistra della linea tratteggiata centrale) e **previsione con banda di confidenza al 95%** (a destra), su **3 orizzonti temporali**:

| Orizzonte | Granularità | Storico (passato) | Previsione (futuro) | Note temporali |
| :--- | :--- | :--- | :--- | :--- |
| `settimana` | Oraria | 168 punti (7 giorni) | 169 punti (ora corrente + 7 giorni) | Fuso `Europe/Rome` |
| `mese` | Giornaliera | 30 punti (30 giorni) | 31 punti (oggi + 30 giorni) | Giorni di calendario |
| `anno` | Mensile | 12 punti (12 mesi) | 13 punti (mese corrente + 12 mesi) | Mesi di calendario |

Per ogni punto futuro il grafico richiede:
- **`valore`**: stima puntuale;
- **`minimo`** e **`massimo`**: estremi dell'intervallo di previsione al **95%**.

---

## 2. Perché proporre `HistGradientBoostingRegressor` (scikit-learn)

Come prima implementazione di riferimento per il gruppo Data Model si propone **`sklearn.ensemble.HistGradientBoostingRegressor`** per i seguenti motivi:

1. **Intervalli di previsione nativi (`loss="quantile"`)**  
   Il frontend richiede esplicitamente una banda al 95% (`minimo`, `valore`, `massimo`). `HistGradientBoostingRegressor` supporta nativamente la *Quantile Regression*: addestrando tre modelli sullo stesso dataset con `quantile=0.025`, `quantile=0.50` (mediana, oppure `loss="squared_error"` per la media) e `quantile=0.975`, si ottiene direttamente l'intervallo di previsione senza dover assumere errori gaussiani o omoschedastici.
2. **Velocità e scalabilità su serie orarie**  
   Utilizza il binning a istogrammi (ispirato a LightGBM), risultando molto più veloce del classico `GradientBoostingRegressor` su centinaia di migliaia di righe orarie (es. 1.000 POD × 8.760 ore/anno).
3. **Zero dipendenze pesanti aggiuntive**  
   È integrato direttamente in `scikit-learn`, semplificando containerizzazione Docker, manutenzione e riproducibilità nel backend Python.
4. **Gestione nativa di categoriche e valori mancanti (`NaN`)**  
   Supporta `categorical_features` (es. categoria socio, `id_impianto`, `id_cabina_primaria`) e gestisce automaticamente eventuali buchi nei dati telemetrici senza imputazioni forzate.
5. **Modellazione di non-linearità e interazioni**  
   Cattura naturalmente interazioni complesse come *ora del giorno × giorno festivo × mese* (consumi) oppure *ora del giorno × stagione × potenza nominale dell'impianto* (produzione FV).

> **Nota di proposta:** `HistGradientBoostingRegressor` è pensato come **baseline solida e pronta per la produzione**. Il team Data Model può ovviamente confrontarlo con alternative (es. LightGBM, CatBoost, Prophet o modelli dedicati per il fotovoltaico) mantenendo invariato il contratto API esposto al backend C#.

---

## 3. Architettura proposta end-to-end

```mermaid
flowchart LR
    DB[(PostgreSQL\nmisure_* + misure_*_orarie\n+ anagrafiche)] --> ETL[Estrazione & Feature\nEngineering]
    ETL --> TRAIN[Job Training Periodico\n3x HistGradientBoostingRegressor\nq0.025 / q0.50 / q0.975]
    TRAIN --> ART[(Artefatti Modello\n.joblib + metriche)]
    ART --> API[Backend Python\nFastAPI - Inferenza]
    DB --> API
    API -->|Contratto API JSON| CS[Backend C#\nHelios.Backend]
    CS --> FE[Frontend Angular\nGraficoPrevisione]
```

- **Training offline / schedulato** (es. 1 volta al mese o alla settimana, come discusso negli appunti DAI): legge lo storico da PostgreSQL, costruisce le feature, addestra e valida i modelli e salva gli artefatti versionati.
- **Inferenza online (o pre-calcolata con cache)** nel **Backend Python**: carica il modello attivo, legge gli ultimi dati storici dal DB per comporre la parte sinistra del grafico (e gli eventuali lag), genera la previsione futura e risponde al **Backend C#**.

---

## 4. Sorgenti dati nel Database

Le serie storiche sono distribuite su due livelli di tabelle (definiti in [`Modelli.cs`](../app-HelioS/backend-csharp/Modelli.cs) e consolidati da [`004-misure.sql`](../app-HelioS/postgres/migrazioni/004-misure.sql)):

- **Consumi (POD):**
  - `misure_pod_orarie`: storico consolidato oltre i 7 giorni (`pod`, `ora`, `id_cer`, `id_cabina_primaria`, `prelievo_kwh`, `immissione_kwh`).
  - `misure_pod`: misure recenti degli ultimi 7 giorni (`pod`, `inizio`, `fine`, `prelievo_kwh`, `immissione_kwh`), da aggregare per ora (`date_trunc('hour', inizio, 'UTC')`) per avere continuità fino all'ora corrente.
  - Anagrafiche soci/utenze: per mappare ogni `pod` alla categoria (`Famiglie`, `Aziende`, `Enti`).
- **Produzione (Impianti FV):**
  - `misure_impianti_orarie`: storico consolidato (`id_inverter`, `ora`, `id_impianto`, `energia_wh`, `potenza_media_w`, …).
  - `misure_impianti`: misure recenti degli ultimi 7 giorni (`energia_ac_totale_wh` cumulativa da differenziare su base oraria, analogamente a `compatta.sql`).
  - Anagrafica impianti: potenza nominale (`kWp`) e mappatura `id_inverter -> id_impianto`.

> **Consiglio operativo:** Creare una **view SQL** (o query centralizzata) `v_consumi_orari` e `v_produzione_oraria` che unisca `misure_*_orarie` + aggregato recente di `misure_*`, convertendo `energia_wh` in `kWh` (`/ 1000.0`). In questo modo training e inferenza leggono esattamente lo stesso schema.

---

## 5. Strategia di modellazione proposta

### 5.1 Gestione dei 3 orizzonti temporali

Fare una previsione ricorsiva ora-per-ora per un intero anno (8.760 passi) introdurrebbe un forte accumulo di errore (*drift*) e costi computazionali inutili. Si propone invece una strategia **per granularità**:

| Orizzonte grafico | Granularità modello | Target `y` | Strategia consigliata |
| :--- | :--- | :--- | :--- |
| `settimana` (+168 ore) | **Oraria** | `kwh_ora` | Modello orario con feature di calendario + lag sicuri (es. `lag_168h` = stessa ora settimana prima, media mobile ultimi 7gg) oppure approccio diretto per fascia oraria. |
| `mese` (+30 giorni) | **Giornaliera** | `kwh_giorno` | Modello addestrato su serie aggregata giornalmente; utilizza lag a `30g` / `365g` e statistiche recenti (media/dev.std ultimi 7 e 30 giorni). |
| `anno` (+12 mesi) | **Giornaliera -> aggregata al mese** *(oppure mensile)* | `kwh_giorno` o `kwh_mese` | Se lo storico ha pochi anni (< 3 anni), addestrare a granularità **giornaliera** e aggregare per mese offre 30× più campioni di training rispetto a un modello puramente mensile. |

### 5.2 Modelli per dominio

1. **Consumi (`consumi`)**
   - Un **modello globale** (unico regressore con feature categorica `categoria` o `pod`) è spesso preferibile a 1.000 modelli separati: sfrutta i pattern comuni della comunità, gestisce meglio i nuovi soci con poco storico (*cold start*) ed è molto più semplice da manutenere.
   - In alternativa: un modello dedicato per i 3 macro-aggregati (`Famiglie`, `Aziende`, `Enti`) + modello globale per singolo POD (usando come feature la media storica del POD / potenza impegnata).
2. **Produzione fotovoltaica (`produzione`)**
   - Modello globale sugli impianti (con `id_impianto` categorico e `potenza_kwp` numerica), oppure normalizzato in **resa specifica (`kWh / kWp`)** e poi moltiplicato per la `potenza_kwp` dell'impianto. Normalizzare per `kWp` permette di fare previsioni sensate anche su nuovi impianti appena aggiunti.
   - Vincolo fisico: azzeramento nelle ore notturne (es. in base all'elevazione solare o filtro `>= 0`).
3. **Costi della componente energia (`costi`)**
   - *Opzione A (semplice, consigliata in fase 1):* derivare i costi moltiplicando la previsione dei consumi (`kWh`) per la tariffa/curva prezzo energia prevista (`€/kWh`, eventualmente per fasce F1/F2/F3 o PUN stimato).
   - *Opzione B:* modello dedicato sui costi storici delle bollette, se le tariffe variano in modo non lineare rispetto al solo consumo.

---

## 6. Feature Engineering

Le feature possono essere divise in tre gruppi:

### A. Feature temporali e di calendario (sempre note nel futuro)
- **Cicliche (seno/coseno)** per preservare la continuità tra 23:00→00:00 e dicembre→gennaio:
  - `ora_sin`, `ora_cos` (solo modello orario)
  - `giorno_sett_sin`, `giorno_sett_cos`
  - `giorno_anno_sin`, `giorno_anno_cos`
  - `mese_sin`, `mese_cos`
- **Discrete / binarie**: `ora`, `giorno_settimana`, `mese`, `is_weekend`, `is_festivo_it` (tramite libreria `holidays` per l'Italia).
- **Per il fotovoltaico**: angolo di elevazione solare / durata del giorno (calcolabile deterministicamente da data, ora e coordinate della CER con `pvlib` o formule astronomiche).

### B. Feature di entità e profilo storico
- Categoriche: `categoria` (`soci`/`aziende`/`enti`), `id_impianto`, `id_cabina_primaria`.
- Numeriche statiche/lente: `potenza_kwp` (impianti), consumo medio storico dell'entità (utile per il modello singolo POD).

### C. Feature autoregressivi (Lag e Rolling) — *attenzione al data leakage*
- Usare **solo lag disponibili all'istante di origine della previsione** (es. per prevedere fino a +7 giorni senza ricorsione, il lag minimo sicuro è `t - 168h`; per il modello giornaliero a +30 giorni, `t - 30g` o statistiche calcolate fino a `t_0`).
- Esempi: `lag_168h` (stessa ora della settimana precedente), `rolling_mean_7d`, `rolling_std_7d`, `lag_365d` (stesso periodo dell'anno precedente, se disponibile).

### D. Feature esogene opzionali (evoluzione futura)
- **Meteo** (irraggiamento GHI, copertura nuvolosa, temperatura esterna): altissimo impatto sulla produzione FV a 7 giorni e sui consumi termici (pompe di calore / climatizzazione). Può essere integrato in una fase 2 tramite API meteo gratuite (es. Open-Meteo).

---

## 7. Esempio di implementazione (Python / scikit-learn)

Di seguito uno scheletro dimostrativo per mostrare la struttura della pipeline di training e inferenza con intervallo al 95%:

```python
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_pinball_loss

QUANTILI = {
    "minimo": 0.025,
    "valore": 0.50,
    "massimo": 0.975,
}

CATEGORICHE = ["categoria"]  # oppure ["id_impianto"] per la produzione

def crea_modelli(categorical_features=CATEGORICHE) -> dict[str, HistGradientBoostingRegressor]:
    return {
        nome: HistGradientBoostingRegressor(
            loss="quantile",
            quantile=q,
            max_iter=300,
            learning_rate=0.05,
            max_leaf_nodes=31,
            min_samples_leaf=20,
            l2_regularization=1.0,
            categorical_features=categorical_features,
            early_stopping=True,
            random_state=42,
        )
        for nome, q in QUANTILI.items()
    }

def allena_e_valuta(df: pd.DataFrame, feature_cols: list[str], target_col: str):
    # Ordinamento rigorosamente cronologico
    df = df.sort_values("istante").reset_index(drop=True)
    X = df[feature_cols]
    y = df[target_col].to_numpy()

    # Validazione temporale (mai train_test_split casuale!)
    tscv = TimeSeriesSplit(n_splits=5)
    mae_scores, coverage_scores = [], []

    for train_idx, val_idx in tscv.split(X):
        modelli = crea_modelli()
        preds = {}
        for nome, modello in modelli.items():
            modello.fit(X.iloc[train_idx], y[train_idx])
            preds[nome] = np.clip(modello.predict(X.iloc[val_idx]), 0.0, None)

        # Post-processing anti quantile-crossing
        minimo = np.minimum(preds["minimo"], preds["valore"])
        massimo = np.maximum(preds["massimo"], preds["valore"])

        mae_scores.append(mean_absolute_error(y[val_idx], preds["valore"]))
        coverage = np.mean((y[val_idx] >= minimo) & (y[val_idx] <= massimo))
        coverage_scores.append(coverage)

    print(f"MAE medio CV: {np.mean(mae_scores):.3f}")
    print(f"Copertura empirica intervallo 95%: {np.mean(coverage_scores) * 100:.1f}%")

    # Addestramento finale su tutto lo storico disponibile
    modelli_finali = crea_modelli()
    for modello in modelli_finali.values():
        modello.fit(X, y)

    return modelli_finali

def prevedi(modelli: dict[str, HistGradientBoostingRegressor], X_futuro: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({
        nome: np.clip(modello.predict(X_futuro), 0.0, None)
        for nome, modello in modelli.items()
    })
    # Garantisce coerenza: 0 <= minimo <= valore <= massimo
    out["minimo"] = np.minimum(out["minimo"], out["valore"])
    out["massimo"] = np.maximum(out["massimo"], out["valore"])
    return out
```

---

## 8. Validazione e metriche di qualità

Per evitare *data leakage* temporale è fondamentale usare **validazione walk-forward / `TimeSeriesSplit`** (mai split casuale). Metriche consigliate per accettare un nuovo modello prima del rilascio:

- **Precisione puntuale:**
  - `MAE` (Mean Absolute Error, in kWh o €) — facile da interpretare per il business.
  - `RMSE` — penalizza maggiormente gli errori sui picchi di consumo/produzione.
  - `wMAPE` (Weighted MAPE: $\sum |y - \hat{y}| / \sum y$) — preferibile al classico MAPE perché non esplode quando la produzione notturna è `0 kWh`.
- **Qualità dell'intervallo al 95%:**
  - **Pinball Loss** sui quantili `0.025` e `0.975`.
  - **Copertura empirica (PICP):** la percentuale di valori reali che cade dentro `[minimo, massimo]` dovrebbe avvicinarsi al **95%** (es. target accettabile 90%–97%). Se risulta troppo stretta, si può applicare **Conformal Prediction** (Split Conformal / CQR) sui residui di validazione per calibrare esattamente la copertura al 95%.

---

## 9. Proposta di contratto API (Backend Python -> Backend C#)

Per integrarsi senza modifiche strutturali con [`GraficoPrevisione`](../app-HelioS/frontend/src/previsione-consumi/previsione-consumi.ts) e [`DatiPrevisione`](../app-HelioS/frontend/src/previsione-consumi/dati-previsione-demo.ts), si propone un endpoint di questo tipo:

`GET /api/v1/previsioni?metrica=consumi&orizzonte=settimana&ambito=categorie`

Esempio di risposta JSON:

```json
{
  "metrica": "consumi",
  "orizzonte": "settimana",
  "unita": "kWh",
  "generato_il": "2026-11-26T15:00:00Z",
  "versione_modello": "hgb-consumi-orario-v1.0",
  "serie": [
    {
      "chiave": "soci",
      "nome": "Famiglie",
      "storico": [
        { "istante": 1795096800000, "valore": 142.5 }
      ],
      "previsione": [
        { "istante": 1795701600000, "valore": 148.2, "minimo": 124.0, "massimo": 175.6 }
      ]
    }
  ]
}
```

> **Nota sull'aggregazione dei totali (`totale=true`):**  
> Attualmente il frontend demo calcola i grafici totali sommando `minimo` e `massimo` delle singole serie (`sommaPrevisioni`). Dal punto di vista statistico, la somma dei quantili al 95% di serie parzialmente indipendenti tende a **sovrastimare** l'ampiezza della banda del totale. Si consiglia quindi che per i grafici totali (`Consumi della comunità`, `Produzione totale`) il backend Python restituisca direttamente una serie aggregata stimata (o riconciliata) sul totale, invece di sommare i limiti delle singole categorie/impianti.

---

## 10. Piano di rilascio incrementale (proposta)

1. **Fase 1 – Baseline Consumi Comunità & Categorie**  
   Estrazione da `misure_pod_orarie` + `misure_pod`, training `HistGradientBoostingRegressor` (3 quantili) sui 3 orizzonti ed esposizione endpoint per i primi due grafici del Portale Interno.
2. **Fase 2 – Produzione Fotovoltaica (Totale & per Impianto)**  
   Estrazione da `misure_impianti_orarie` + `misure_impianti`, normalizzazione per `kWp`, vincolo notturno ed esposizione per gli altri due grafici del Portale Interno.
3. **Fase 3 – Portale Soci (Consumi e Costi singolo POD)**  
   Modello globale per singolo POD + calcolo della componente costi.
4. **Fase 4 – Rifinitura e automazione**  
   Job schedulato di ri-addestramento mensile, eventuale calibrazione Conformal degli intervalli e integrazione di feature meteo per il fotovoltaico.

---

## 11. Punti aperti da concordare con il team Data Model (DAI)

Trattandosi di una proposta, restano da allineare con il team DAI i seguenti aspetti:

- [ ] **Scelta definitiva dell'algoritmo:** conferma di `HistGradientBoostingRegressor` come baseline (o preferenza per LightGBM / altro).
- [ ] **Profondità dello storico disponibile:** quanti mesi/anni di dati sintetici o reali sono presenti in DB per il training dell'orizzonte `anno`?
- [ ] **Calcolo dei costi (`metrica="costi"`):** derivazione deterministica da `consumi_previsti × tariffa` oppure modello separato sulle bollette?
- [ ] **Feature meteo:** disponibilità o meno di serie meteo storiche e forecast (soprattutto per la produzione FV su orizzonte `settimana`).
- [ ] **Strategia di caching e refresh:** inferenza calcolata on-demand alla richiesta HTTP oppure pre-calcolata da un batch orario/giornaliero e salvata in DB/cache?
- [ ] **Aggregazione degli intervalli:** conferma della previsione diretta per i grafici totali rispetto alla somma dei quantili delle singole serie.
