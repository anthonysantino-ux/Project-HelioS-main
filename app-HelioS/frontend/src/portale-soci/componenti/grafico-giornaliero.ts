import { BarraPrelievo } from './barra-prelievo';
import { Component, computed, input } from '@angular/core';
import type { ConsumiRecenti } from '../api/letture-e-consumi.service';
import { SuggerimentoBarra } from '../../suggerimento-barra';
import { giorno } from '../rendiconti-e-formati';

@Component({
  selector: 'app-grafico-giornaliero',
  imports: [BarraPrelievo, SuggerimentoBarra],
  templateUrl: './grafico-giornaliero.html',
  styles: [':host { display: contents }'],
})
export class GraficoGiornaliero {
  readonly giorni = input.required<ConsumiRecenti['giorni']>();
  readonly taccheGiornaliere = computed(() => {
    const massimo = Math.max(1, ...this.giorni().map(giorno => giorno.prelievo));
    const intervallo = massimo / 4;
    const ordine = 10 ** Math.floor(Math.log10(intervallo));
    const passo = ([1, 2, 2.5, 5].find(valore => valore * ordine >= intervallo) ?? 10) * ordine;
    return [4 * passo, 3 * passo, 2 * passo, passo, 0];
  });
  readonly massimoGiornaliero = computed(() => this.taccheGiornaliere()[0]);
  readonly kwhGiornalieri = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 2 });
  readonly giorno = giorno;

  descrizioneGiorno(dato: { data: string; prelievo: number; condivisa: number }) {
    const formato = this.kwhGiornalieri;
    return [
      giorno(dato.data),
      'Totale ' + formato.format(dato.prelievo) + ' kWh',
      'Condivisi ' + formato.format(dato.condivisa) + ' kWh',
      'Non condivisi ' + formato.format(dato.prelievo - dato.condivisa) + ' kWh',
    ].join(' · ');
  }
}
