import { Component, ElementRef, OnDestroy, afterRenderEffect, input, viewChild } from '@angular/core';
import { BarChart } from 'echarts/charts';
import { GridComponent, TooltipComponent } from 'echarts/components';
import { init, use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';

import type { Misura } from '../api/letture-e-consumi.service';

use([BarChart, GridComponent, TooltipComponent, CanvasRenderer]);

@Component({
  selector: 'app-grafico',
  template: '<div #area class="h-96 w-full" role="img" aria-label="Potenza AC delle ultime letture in kilowatt"></div>',
})
export class Grafico implements OnDestroy {
  readonly misure = input.required<Misura[]>();
  private readonly area = viewChild.required<ElementRef<HTMLDivElement>>('area');
  private grafico?: ReturnType<typeof init>;
  private osservatore?: ResizeObserver;

  constructor() {
    afterRenderEffect(() => {
      const area = this.area().nativeElement;
      if (!this.grafico) {
        this.grafico = init(area);
        this.osservatore = new ResizeObserver(() => this.grafico?.resize());
        this.osservatore.observe(area);
      }
      const letture = this.misure();
      this.grafico.setOption({
        tooltip: { trigger: 'item', confine: true, renderMode: 'richText', backgroundColor: '#f7fcfa',
          borderColor: '#a6cbbd', borderWidth: 1, textStyle: { color: '#164e40' } },
        grid: { left: 12, right: 50, top: 8, bottom: 24, containLabel: true },
        xAxis: { type: 'value' },
        yAxis: { type: 'category', inverse: true, data: letture.map(m =>
          m.id_inverter + ' · ' + new Date(m.istante).toLocaleTimeString('it-IT')) },
        series: [{ name: 'Potenza (kW)', type: 'bar', color: '#247662', label: { show: true, position: 'right' },
          data: letture.map(m => Number((m.potenza_ac_w / 1000).toFixed(3))) }],
      });
    });
  }

  ngOnDestroy() {
    this.osservatore?.disconnect();
    this.grafico?.dispose();
  }
}
