import { Component, ElementRef, afterRenderEffect, computed, input, signal, viewChild } from '@angular/core';
import { LineChart, type LineSeriesOption } from 'echarts/charts';
import { GridComponent, MarkLineComponent, TooltipComponent } from 'echarts/components';
import { init, use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import { campioniPerOra as campioniPerIntervallo, curvaOraria } from '../portale-soci/componenti/curva-oraria';
import {
  type AndamentoConsumiDemo, creaPrevisioneDemo, fusoItaliano, type ImpiantoDemo, type MetricaPrevisione,
  type Orizzonte, orizzonti, type ProfiloOrario, sommaPrevisioni,
} from './dati-previsione-demo';

use([LineChart, GridComponent, MarkLineComponent, TooltipComponent, CanvasRenderer]);

const formatoNumero = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 3 });
const formatoEuro = new Intl.NumberFormat('it-IT', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const etichettaGiorno = { day: 'numeric', month: 'short' } as const;
const etichettaMese = { month: 'short', year: '2-digit' } as const;
const formati = {
  settimana: {
    asse: new Intl.DateTimeFormat('it-IT', { ...etichettaGiorno, timeZone: fusoItaliano }),
    dettaglio: new Intl.DateTimeFormat('it-IT', {
      ...etichettaGiorno, year: 'numeric', hour: '2-digit', minute: '2-digit',
      timeZone: fusoItaliano, timeZoneName: 'shortOffset',
    }),
  },
  mese: {
    asse: new Intl.DateTimeFormat('it-IT', { ...etichettaGiorno, timeZone: 'UTC' }),
    dettaglio: new Intl.DateTimeFormat('it-IT', { dateStyle: 'long', timeZone: 'UTC' }),
  },
  anno: {
    asse: new Intl.DateTimeFormat('it-IT', { ...etichettaMese, timeZone: 'UTC' }),
    dettaglio: new Intl.DateTimeFormat('it-IT', { month: 'long', year: 'numeric', timeZone: 'UTC' }),
  },
};

export interface SorgentePrevisione {
  profilo: ProfiloOrario;
  nome?: string;
  colore?: string;
  impianto?: ImpiantoDemo;
  andamento?: AndamentoConsumiDemo;
}

@Component({
  selector: 'app-grafico-previsione',
  templateUrl: './previsione-consumi.html',
  styleUrl: './previsione-consumi.css',
  host: { '[class.tema-scuro]': 'tema() === "dark"' },
})
export class GraficoPrevisione {
  readonly titolo = input.required<string>();
  readonly sorgenti = input.required<readonly SorgentePrevisione[]>();
  readonly metrica = input<MetricaPrevisione>('consumi');
  readonly riferimento = input<Date>();
  readonly totale = input(false);
  readonly tema = input<'dark'>();
  readonly orizzonte = signal<Orizzonte>('anno');
  readonly valoriAperti = signal(false);
  readonly opzioni: Orizzonte[] = ['settimana', 'mese', 'anno'];
  readonly orizzonti = orizzonti;
  readonly titoloId = computed(() => 'grafico-previsione-' + this.metrica() + (this.totale() ? '-totale' : ''));
  readonly confronto = computed(() => this.sorgenti().length > 1 && !this.totale());
  readonly formato = computed(() => this.metrica() === 'costi' ? formatoEuro : formatoNumero);
  private readonly adesso = new Date();
  private readonly area = viewChild.required<ElementRef<HTMLDivElement>>('area');
  private readonly dati = computed(() => {
    const orizzonte = this.orizzonte();
    const metrica = this.metrica();
    const serie = this.sorgenti().map(({ nome, colore, profilo, impianto, andamento }) => ({
      nome, colore,
      dati: creaPrevisioneDemo(orizzonte, profilo, this.riferimento() ?? this.adesso, metrica, impianto, andamento),
    }));
    return this.totale()
      ? [{ nome: undefined, colore: undefined, dati: sommaPrevisioni(serie.map(serie => serie.dati)) }]
      : serie;
  });
  readonly scala = computed(() => {
    if (this.metrica() === 'costi') return { unita: '€', divisore: 1 };
    const picco = Math.max(...this.dati().map(({ dati }) =>
      Math.max(...dati.storico.map(p => p.valore), ...dati.previsione.map(p => p.massimo))));
    return picco >= 1000 ? { unita: 'MWh', divisore: 1000 } : { unita: 'kWh', divisore: 1 };
  });
  readonly serie = computed(() => {
    const formato = formati[this.orizzonte()].dettaglio;
    const { divisore } = this.scala();
    const date = [...this.dati()[0].dati.storico, ...this.dati()[0].dati.previsione]
      .map(punto => formato.format(punto.istante));
    return this.dati().map(({ nome, colore, dati }) => ({
      nome, colore,
      righe: [
        ...dati.storico.map(p => ({
          istante: p.istante, valore: p.valore / divisore, minimo: null, massimo: null,
        })),
        ...dati.previsione.map(p => ({
          istante: p.istante, valore: p.valore / divisore, minimo: p.minimo / divisore, massimo: p.massimo / divisore,
        })),
      ].map((punto, indice) => ({ ...punto, data: date[indice] })),
    }));
  });

  constructor() {
    afterRenderEffect({
      write: onCleanup => {
        const area = this.area().nativeElement;
        const grafico = init(area, this.tema());
        const osservatore = new ResizeObserver(() => {
          grafico.dispatchAction({ type: 'hideTip' });
          grafico.resize();
        });
        osservatore.observe(area);
        onCleanup(() => {
          osservatore.disconnect();
          grafico.dispose();
        });
        return grafico;
      },
      mixedReadWrite: grafico => {
        const orizzonte = this.orizzonte();
        const { puntiPerLato: centro, passoEtichette, centro: etichettaCentro } = orizzonti[orizzonte];
        const serie = this.serie();
        const righe = serie[0].righe;
        const { unita } = this.scala();
        const scuro = this.tema() === 'dark';
        const storico = scuro ? '#93c7ff' : '#247662';
        const previsto = scuro ? '#ccb8ff' : '#6542a5';
        const separatore = scuro ? '#acbad0' : '#5c7067';
        const confine = centro / (righe.length - 1);
        const campioneCentrale = centro * campioniPerIntervallo;
        const ascisse = Array.from({ length: (righe.length - 1) * campioniPerIntervallo + 1 }, (_, i) => String(i));
        const numero = this.formato();
        const valore = (dato: number) => numero.format(dato) + ' ' + unita;
        const linee = serie.flatMap<LineSeriesOption>(({ righe, colore: coloreSerie }, i) => {
          const colore = serie.length > 1 ? coloreSerie : undefined;
          const curva = curvaOraria(righe.map(punto => punto.valore));
          const minimo = curvaOraria(righe.map(punto => punto.minimo)).map((limite, indice) =>
            limite === null ? null : Math.min(limite, curva[indice]!));
          const ampiezza = curvaOraria(righe.map(punto => punto.massimo)).map((limite, indice) =>
            limite === null ? null : Math.max(limite, curva[indice]!) - minimo[indice]!);
          const coloreStorico = colore ? colore + '9c' : storico;
          const colorePrevisto = colore ?? previsto;
          const stack = 'intervallo-' + i;
          return [
            {
              type: 'line', stack, stackStrategy: 'all',
              silent: true, showSymbol: false, lineStyle: { opacity: 0 },
              data: minimo,
            },
            {
              type: 'line', stack, stackStrategy: 'all',
              silent: true, showSymbol: false, lineStyle: { opacity: 0 },
              areaStyle: { color: colorePrevisto, opacity: colore ? 0.12 : scuro ? 0.27 : 0.19 },
              data: ampiezza,
            },
            {
              type: 'line', showSymbol: false, z: 3,
              data: curva,
              lineStyle: {
                color: {
                  type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
                  colorStops: [
                    { offset: 0, color: coloreStorico },
                    { offset: confine, color: coloreStorico },
                    { offset: confine, color: colorePrevisto },
                    { offset: 1, color: colorePrevisto },
                  ],
                },
              },
              markLine: i === 0 ? {
                silent: true,
                symbol: 'none',
                lineStyle: { type: 'dashed', color: separatore },
                label: { position: 'end', formatter: etichettaCentro, color: separatore },
                data: [{ xAxis: String(campioneCentrale) }],
              } : undefined,
            },
          ];
        });

        grafico().setOption({
          backgroundColor: 'transparent',
          animation: false,
          grid: { top: 40, right: 16, bottom: 35, left: 65 },
          tooltip: {
            trigger: 'axis',
            triggerOn: 'mousemove|click',
            confine: true,
            formatter: (parametri: { dataIndex: number } | { dataIndex: number }[]) => {
              const campione = Array.isArray(parametri) ? parametri[0]?.dataIndex : parametri.dataIndex;
              const vicino = Math.round(campione / campioniPerIntervallo);
              const indice = campione < campioneCentrale ? Math.min(vicino, centro - 1) : vicino;
              const punto = righe[indice];
              if (!punto) return '';
              if (serie.length > 1) {
                const titolo = punto.minimo === null ? 'Storico' : 'Previsione e intervallo al 95%';
                return [punto.data, titolo, ...serie.map(({ nome, colore, righe }) => {
                  const { valore: stima, minimo, massimo } = righe[indice];
                  const simbolo = `<span style="color:${colore}">●</span>`;
                  const intervallo = minimo === null || massimo === null
                    ? '' : ` (${numero.format(minimo)}–${numero.format(massimo)} ${unita})`;
                  return `${simbolo} ${nome} · ${valore(stima)}${intervallo}`;
                })].join('<br>');
              }
              if (punto.minimo === null || punto.massimo === null) {
                return [punto.data, 'Storico · ' + valore(punto.valore)].join('<br>');
              }
              return [punto.data, 'Previsione · ' + valore(punto.valore),
                'Limite inferiore · ' + valore(punto.minimo),
                'Limite superiore · ' + valore(punto.massimo)].join('<br>');
            },
          },
          xAxis: {
            type: 'category',
            data: ascisse,
            boundaryGap: false,
            axisTick: { show: false },
            axisLabel: {
              hideOverlap: true,
              interval: (indice: number) =>
                (indice - campioneCentrale) % (passoEtichette * campioniPerIntervallo) === 0,
              formatter: (ascissa: string) => {
                const punto = righe[Number(ascissa) / campioniPerIntervallo];
                return punto ? formati[orizzonte].asse.format(punto.istante) : '';
              },
            },
          },
          yAxis: {
            type: 'value', min: 0, name: unita,
            axisLabel: { formatter: (dato: number) => numero.format(dato) },
          },
          series: linee,
        }, { replaceMerge: ['series'] });
      },
    });
  }
}
