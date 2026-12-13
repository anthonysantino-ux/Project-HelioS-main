import { Component, ElementRef, afterRenderEffect, input, viewChild } from '@angular/core';
import { LineChart } from 'echarts/charts';
import { GridComponent, TooltipComponent } from 'echarts/components';
import { init, use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import type { FasciaConsumo } from '../api/letture-e-consumi.service';
import { curvaOraria, minutiPerPasso } from './curva-oraria';

use([LineChart, GridComponent, TooltipComponent, CanvasRenderer]);

@Component({
  selector: 'app-profilo-consumi',
  templateUrl: './profilo-consumi.html',
})
export class ProfiloConsumi {
  readonly profilo = input.required<FasciaConsumo[]>();
  readonly titolo = input('Consumi medi durante la giornata');
  readonly messaggio = input('');
  readonly descrizione = input('Prelievo medio per ora (kWh). Orari italiani. Valori intermedi interpolati.');
  readonly etichettaGrafico = input('Grafico del prelievo medio nelle 24 ore');
  readonly colore = input('#247662');
  readonly tema = input<'dark'>();
  private readonly area = viewChild<ElementRef<HTMLDivElement>>('area');

  constructor() {
    afterRenderEffect(onCleanup => {
      const area = this.area()?.nativeElement;
      if (!area) return;

      const grafico = init(area, this.tema());
      const osservatore = new ResizeObserver(() => grafico.resize());
      osservatore.observe(area);
      onCleanup(() => {
        osservatore.disconnect();
        grafico.dispose();
      });

      const medie = new Map(this.profilo().map(fascia => [fascia.ora, fascia.media_kwh]));
      const ore = Array.from({ length: 24 }, (_, ora) => ora);
      const curva = curvaOraria(ore.map(ora => medie.get(ora) ?? null));
      const orari = curva.map((_, i) => {
        const minuti = i * minutiPerPasso;
        return String(Math.floor(minuti / 60)).padStart(2, '0') + ':' + String(minuti % 60).padStart(2, '0');
      });
      const formato = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 3 });
      grafico.setOption({
        backgroundColor: 'transparent',
        grid: { top: 20, right: 20, bottom: 38, left: 48 },
        tooltip: {
          trigger: 'axis',
          valueFormatter: (valore: unknown) => typeof valore === 'number' ? formato.format(valore) + ' kWh' : 'Dato assente',
        },
        xAxis: {
          type: 'category',
          data: orari,
          boundaryGap: false,
          axisLabel: { interval: (_: number, orario: string) => orario.endsWith(':00'), hideOverlap: true },
          axisTick: { show: false },
        },
        yAxis: { type: 'value', min: 0 },
        series: [{
          type: 'line',
          color: this.colore(),
          showSymbol: false,
          data: curva,
        }],
      });
    });
  }

}
