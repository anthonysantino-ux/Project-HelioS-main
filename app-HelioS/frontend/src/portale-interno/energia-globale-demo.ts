import { impianti } from './impianti';
import type { Categoria, EnergiaGlobale, Gruppo, Metrica, Ripartizione } from './energia-globale.service';

const pesiConsumi: Record<Gruppo, number> = {
  soci: 16,
  aziende: 12,
  enti: 5,
};
const pesoProduzione = 27;
const unGiorno = 86_400_000;
const calendario = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit',
});

export function creaDatiDemo(metrica: Metrica, categoria: Categoria = 'tutti', oggi = new Date()): EnergiaGlobale {
  if (metrica === 'produzione') {
    const dati = creaSerieDemo('produzione', undefined, oggi);
    const potenza = impianti.reduce((somma, p) => somma + p.kwp, 0);
    const quote = (kwh: number) => Object.fromEntries(impianti.map(p => [p.nome, kwh * p.kwp / potenza]));
    return {
      giorni: dati.giorni.map(p => ({ ...p, perImpianto: quote(p.kwh) })),
      mesi: dati.mesi.map(p => ({ ...p, perImpianto: quote(p.kwh) })),
      profiloOrario: dati.profiloOrario.map(p => ({ ...p, perImpianto: quote(p.mediaKwh) })),
    };
  }
  if (categoria !== 'tutti') return creaSerieDemo('consumi', categoria, oggi);

  const soci = creaSerieDemo('consumi', 'soci', oggi);
  const aziende = creaSerieDemo('consumi', 'aziende', oggi);
  const enti = creaSerieDemo('consumi', 'enti', oggi);
  return {
    giorni: soci.giorni.map((punto, i) => ({
      data: punto.data, ...sommaQuote({ soci: punto.kwh, aziende: aziende.giorni[i].kwh, enti: enti.giorni[i].kwh }),
    })),
    mesi: soci.mesi.map((punto, i) => ({
      mese: punto.mese, ...sommaQuote({ soci: punto.kwh, aziende: aziende.mesi[i].kwh, enti: enti.mesi[i].kwh }),
    })),
    profiloOrario: soci.profiloOrario.map((punto, i) => ({
      ora: punto.ora, mediaKwh: punto.mediaKwh + aziende.profiloOrario[i].mediaKwh + enti.profiloOrario[i].mediaKwh,
    })),
  };
}

function sommaQuote(perCategoria: Ripartizione) {
  return { kwh: perCategoria.soci + perCategoria.aziende + perCategoria.enti, perCategoria };
}

function creaSerieDemo(metrica: Metrica, gruppo: Gruppo | undefined, oggi: Date): EnergiaGlobale {
  const parti = calendario.formatToParts(oggi);
  const anno = Number(parti.find(p => p.type === 'year')?.value);
  const mese = Number(parti.find(p => p.type === 'month')?.value);
  const giorno = Number(parti.find(p => p.type === 'day')?.value);
  const fine = Date.UTC(anno, mese - 1, giorno);
  const ultimoGiorno = new Date(fine - unGiorno);
  const inizio = Date.UTC(ultimoGiorno.getUTCFullYear(), ultimoGiorno.getUTCMonth() - 11, 1);
  const recente = fine - 30 * unGiorno;
  const giorni: EnergiaGlobale['giorni'] = [];
  const mesi = new Map<string, number>();
  const sommeOrarie = Array<number>(24).fill(0);
  const peso = metrica === 'produzione' ? pesoProduzione : pesiConsumi[gruppo!];

  for (let istante = inizio; istante < fine; istante += unGiorno) {
    const data = new Date(istante);
    const etichetta = data.toISOString().slice(0, 10);
    const chiaveMese = etichetta.slice(0, 7);
    const stagione = Math.cos((data.getUTCMonth() - 6) * Math.PI / 6);
    const variazione = 1 + 0.13 * Math.sin(istante / unGiorno * 1.7);
    const fineSettimana = [0, 6].includes(data.getUTCDay());
    let totale = 0;

    for (let ora = 0; ora < 24; ora++) {
      const sole = Math.max(0, Math.sin((ora - 6) * Math.PI / 12));
      const sera = Math.exp(-((ora - 19) ** 2) / 13);
      const lavoro = Math.exp(-((ora - 12) ** 2) / 20);
      const profilo = metrica === 'produzione'
        ? sole ** 1.6 * (2.5 + 0.85 * stagione)
        : (0.32 + (gruppo === 'soci' ? sera + 0.35 * lavoro : lavoro * (fineSettimana ? 0.42 : 1.15)))
          * (1 - 0.11 * stagione);
      const kwh = Math.round(peso * profilo * variazione);
      totale += kwh;
      if (istante >= recente) sommeOrarie[ora] += kwh;
    }

    mesi.set(chiaveMese, (mesi.get(chiaveMese) ?? 0) + totale);
    if (istante >= recente) giorni.push({ data: etichetta, kwh: totale });
  }

  return {
    giorni,
    mesi: Array.from(mesi, ([mese, kwh]) => ({ mese, kwh })),
    profiloOrario: sommeOrarie.map((somma, ora) => ({ ora, mediaKwh: somma / giorni.length })),
  };
}
