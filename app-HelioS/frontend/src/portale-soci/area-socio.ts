import { DatePipe } from '@angular/common';
import { SessioneAccesso } from '../accesso/sessione-accesso';
import { LettureInverter } from './componenti/letture-inverter';
import { AnagraficaPersonale } from './componenti/anagrafica-personale';
import { Component, computed, inject, input, signal } from '@angular/core';
import { rxResource } from '@angular/core/rxjs-interop';
import { catchError, of } from 'rxjs';
import { LettureEConsumiService } from './api/letture-e-consumi.service';
import { consumiRecentiDemo, ultimoGiornoCompleto } from './dati-demo/consumi-recenti-demo';
import { energia, rendiconti } from './rendiconti-e-formati';
import { GraficoAnnuale } from './componenti/grafico-annuale';
import { ProfiloConsumi } from './componenti/profilo-consumi';
import { RiepilogoPersonale } from './componenti/riepilogo-personale';
import { SelettoreMese } from './componenti/selettore-mese';
import { GraficoGiornaliero } from './componenti/grafico-giornaliero';
import { NavigazioneSocio } from './componenti/navigazione-socio';
import { Simulatore } from './componenti/simulatore-risparmio';
import { RiepilogoPrelievo } from './componenti/riepilogo-prelievo';
import { GraficoPrevisione } from '../previsione-consumi/previsione-consumi';
import profiloImpresa from './dati-demo/profilo-consumi-demo.json';
import datiSoci from './dati-demo/soci-demo.json';

const soci = [
  { id: 'SOC001', categoria: 'Impresa', rendiconti, profilo: profiloImpresa },
  { id: 'SOC002', categoria: 'Famiglia', ...datiSoci.SOC002 },
  { id: 'SOC010', categoria: 'Ente', ...datiSoci.SOC010 },
];
const prezzoEsempio = 0.25;

const pagine = [
  { id: 'home', titolo: 'Home' },
  { id: 'anagrafica', titolo: 'Anagrafica' },
  { id: 'andamenti', titolo: 'Andamenti' },
  { id: 'simulatore', titolo: 'Simulatore di risparmio' },
  { id: 'previsione', titolo: 'Previsione' },
];

function paginaDaUrl() {
  const hash = location.hash === '#previsione-consumi' ? '#previsione' : location.hash;
  return pagine.find(pagina => '#' + pagina.id === hash) ?? pagine[0];
}

@Component({
  selector: 'app-area-socio',
  imports: [DatePipe, GraficoGiornaliero, NavigazioneSocio, SelettoreMese, RiepilogoPersonale, GraficoAnnuale, ProfiloConsumi,
    LettureInverter, Simulatore, RiepilogoPrelievo, GraficoPrevisione, AnagraficaPersonale],
  templateUrl: './area-socio.html',
  host: {
    '(window:hashchange)': 'aggiornaPagina()',
    '(window:focus)': 'aggiornaPeriodo()',
  },
})
export class AreaSocio {
  private readonly backend = inject(LettureEConsumiService);
  readonly sessione = inject(SessioneAccesso);
  readonly socioId = input.required<string>();
  readonly pagine = pagine;
  readonly pagina = signal(paginaDaUrl());
  readonly riferimentoPrevisione = computed(() => this.pagina().id === 'previsione' ? new Date() : undefined);
  readonly socio = computed(() => soci.find(socio => socio.id === this.socioId())!);
  readonly fine = signal(ultimoGiornoCompleto());
  readonly andamentoApi = rxResource({
    params: () => this.pagina().id === 'andamenti' ? this.socio().id : undefined,
    stream: ({ params, abortSignal }) => this.backend.andamento(params, abortSignal).pipe(catchError(() => of(null))),
  });
  readonly periodi = computed(() => {
    const storico = this.andamentoApi.value()?.storico;
    if (!storico?.length) return this.socio().rendiconti;
    return storico.map(r => ({
      mese: r.mese, prelievo: r.prelievoKwh, condivisa: r.quotaBubyKwh,
      quota: r.prelievoKwh ? 100 * r.quotaBubyKwh / r.prelievoKwh : 0, beneficio: r.beneficioStimatoEur,
    }));
  });
  readonly ultimoDemo = computed(() => this.socio().rendiconti.at(-1)!);
  readonly recenti = computed(() => consumiRecentiDemo(
    this.fine(), this.socio().profilo, prezzoEsempio, this.socio().categoria === 'Famiglia',
    this.ultimoDemo().quota / 100,
  ));
  readonly baseSimulazione = computed(() => {
    const mesi = this.socio().rendiconti.map(r => ({
      mese: r.mese, prelievo: r.prelievo, prezzo_kwh: prezzoEsempio,
      quota_annua_eur: 60, rimborso_buby_eur: r.beneficio,
    })).sort((a, b) => a.mese.localeCompare(b.mese));
    return { sottoscrizione: mesi[0].mese + '-01', mesi };
  });
  readonly energia = energia;
  readonly corrente = signal(rendiconti[rendiconti.length - 1].mese);
  readonly dato = computed(() => {
    const periodi = this.periodi();
    return periodi.find(r => r.mese === this.corrente()) ?? periodi[periodi.length - 1];
  });

  aggiornaPagina() {
    this.aggiornaPeriodo();
    this.pagina.set(paginaDaUrl());
  }

  aggiornaPeriodo() {
    this.fine.set(ultimoGiornoCompleto());
  }
}
