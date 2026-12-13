import { DatePipe } from '@angular/common';
import { TestataInterna } from './componenti/testata-interna';
import { Component, computed, inject, signal } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute } from '@angular/router';
import { catchError, of, switchMap } from 'rxjs';
import { Categoria, EnergiaGlobaleService, Metrica } from './energia-globale.service';
import { GraficoEnergia } from './grafico-energia';
import { ProfiloConsumi } from '../portale-soci/componenti/profilo-consumi';

const giorno = new Intl.DateTimeFormat('it-IT', { day: 'numeric', month: 'short', timeZone: 'UTC' });
const mese = new Intl.DateTimeFormat('it-IT', { month: 'short', year: '2-digit', timeZone: 'UTC' });
const numero = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 1 });

@Component({
  selector: 'app-dashboard-energia',
  imports: [DatePipe, TestataInterna, GraficoEnergia, ProfiloConsumi],
  templateUrl: './dashboard-energia.html',
})
export class DashboardEnergia {
  private readonly servizio = inject(EnergiaGlobaleService);
  readonly metrica: Metrica = inject(ActivatedRoute).snapshot.data['metrica'];
  readonly produzione = toSignal(this.metrica === 'produzione'
    ? this.servizio.produzionePrevista().pipe(catchError(() => of(null))) : of(null));
  readonly stime = computed(() => (this.produzione()?.impianti ?? []).map(p => ({
    etichetta: p.idImpianto + ' · ' + p.mese, kwh: p.energiaKwh,
  })));
  readonly usaCategorie = this.metrica === 'consumi';
  readonly titolo = this.metrica === 'consumi' ? 'Consumi globali' : 'Produzione globale';
  readonly categoria = signal<Categoria>('tutti');
  readonly categorie = [
    { valore: 'tutti', nome: 'Tutti insieme' },
    { valore: 'soci', nome: 'Soci' },
    { valore: 'aziende', nome: 'Aziende' },
    { valore: 'enti', nome: 'Enti' },
  ] as const;
  readonly impianto = signal('');
  readonly impianti = computed(() => {
    const dati = this.risultato()?.dati;
    return [...new Set([...(dati?.giorni ?? []), ...(dati?.mesi ?? [])].flatMap(p => Object.keys(p.perImpianto ?? {})))].sort();
  });
  readonly impilato = computed(() => !this.impianto() && this.categoria() === 'tutti');

  readonly risultato = toSignal(
    this.usaCategorie
      ? toObservable(this.categoria).pipe(
        switchMap(categoria => this.servizio.carica(this.metrica, categoria)),
      )
      : this.servizio.carica(this.metrica),
  );
  readonly giorni = computed(() => (this.risultato()?.dati.giorni ?? []).map(punto => ({
    ...punto, kwh: this.valore(punto.perImpianto, punto.kwh), etichetta: giorno.format(new Date(punto.data + 'T00:00:00Z')),
  })));
  readonly mesi = computed(() => (this.risultato()?.dati.mesi ?? []).map(punto => ({
    ...punto, kwh: this.valore(punto.perImpianto, punto.kwh), etichetta: mese.format(new Date(punto.mese + '-01T00:00:00Z')),
  })));
  readonly ore = computed(() => (this.risultato()?.dati.profiloOrario ?? []).filter(p => !this.impianto() || p.perImpianto?.[this.impianto()] !== undefined).map(punto => ({
    ora: punto.ora, media_kwh: this.valore(punto.perImpianto, punto.mediaKwh),
  })));
  readonly totale30 = computed(() => this.giorni().reduce((somma, punto) => somma + punto.kwh, 0));
  readonly totaleAnno = computed(() => this.mesi().reduce((somma, punto) => somma + punto.kwh, 0));
  readonly numero = numero;

  private valore(quote: Record<string, number> | undefined, totale: number): number {
    if (this.usaCategorie || !quote) return totale;
    const id = this.impianto();
    return id ? (quote[id] ?? 0) : Object.values(quote).reduce((somma, kwh) => somma + kwh, 0);
  }

  aggiornaCategoria(valore: string) {
    const categoria = this.categorie.find(opzione => opzione.valore === valore);
    if (categoria) this.categoria.set(categoria.valore);
  }
}
