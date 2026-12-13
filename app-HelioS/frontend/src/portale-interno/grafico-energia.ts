import { Component, computed, input } from '@angular/core';
import { SuggerimentoBarra } from '../suggerimento-barra';
import { impianti } from './impianti';
import { categorieEnergia, ValoreEnergia } from './energia-globale.service';

interface PuntoEnergia extends ValoreEnergia {
  etichetta: string;
}

@Component({
  selector: 'app-grafico-energia',
  imports: [SuggerimentoBarra],
  template: `
    <section class="scheda grafico">
      <h2>{{ titolo() }}</h2>
      <p>{{ descrizione() }}</p>
      @if (punti().length) {
        @if (impilato()) {
          <ul class="legenda-energia" aria-label="Legenda">
            @for (gruppo of gruppi(); track gruppo) {
              <li><span [style.background]="colore(gruppo, $index)" aria-hidden="true"></span>{{ nome(gruppo) }}</li>
            }
          </ul>
        }
        <div class="scorrimento">
          <div class="area-grafico">
            <div class="asse-y">
              <span>{{ numero.format(massimo()) }}</span>
              <span>{{ numero.format(massimo() / 2) }}</span>
              <span>0</span>
            </div>
            <div class="serie" [style.grid-template-columns]="'repeat(' + punti().length + ', minmax(0, 1fr))'"
              [style.min-width.px]="punti().length * (intervalloEtichette() === 1 ? 47 : 16)">
              @for (punto of punti(); track $index) {
                <div class="colonna" tabindex="0" [suggerimentoBarra]="descrivi(punto)" temaBarra="interno" [attr.aria-label]="descrivi(punto)">
                  <div class="traccia">
                    <div class="barra-dato" [class.impilata]="impilato()" [style.height.%]="100 * punto.kwh / massimo()">
                      @if (impilato() && punto.kwh > 0) {
                        @for (gruppo of gruppi(); track gruppo) {
                          <span [style.background]="colore(gruppo, $index)" [style.height.%]="100 * quota(punto, gruppo) / punto.kwh"
                            [attr.data-dettaglio-barra]="punto.etichetta + '\n' + dettaglio(punto, gruppo)"></span>
                        }
                      }
                    </div>
                  </div>
                  <span class="etichetta-asse">{{ $index % intervalloEtichette() === 0 ? punto.etichetta : '' }}</span>
                </div>
              }
            </div>
          </div>
        </div>
        <details>
          <summary>Valori del grafico</summary>
          <table>
            <thead><tr>
              <th scope="col">Periodo</th>
              @if (impilato()) {
                @for (gruppo of gruppi(); track gruppo) {
                  <th scope="col">{{ nome(gruppo) }} (kWh)</th>
                }
              }
              <th scope="col">Totale (kWh)</th>
            </tr></thead>
            <tbody>
              @for (punto of punti(); track $index) {
                <tr>
                  <th scope="row">{{ punto.etichetta }}</th>
                  @if (impilato()) {
                    @for (gruppo of gruppi(); track gruppo) {
                      <td>{{ numero.format(quota(punto, gruppo)) }}</td>
                    }
                  }
                  <td>{{ numero.format(punto.kwh) }}</td>
                </tr>
              }
            </tbody>
          </table>
        </details>
      } @else {
        <p>{{ messaggioVuoto() }}</p>
      }
    </section>
  `,
})
export class GraficoEnergia {
  readonly titolo = input.required<string>();
  readonly descrizione = input.required<string>();
  readonly punti = input.required<PuntoEnergia[]>();
  readonly intervalloEtichette = input(1);
  readonly impilato = input(false);
  readonly messaggioVuoto = input('Nessun dato disponibile.');
  readonly gruppi = computed<readonly string[]>(() => {
    const punti = this.punti();
    if (punti.some(p => p.perImpianto)) {
      return [...new Set(punti.flatMap(p => Object.keys(p.perImpianto ?? {})))].sort();
    }
    return categorieEnergia;
  });
  nome(id: string) {
    return this.punti().some(p => p.perImpianto) ? id : ({ soci: 'Soci', aziende: 'Aziende', enti: 'Enti' } as Record<string, string>)[id];
  }
  quota(p: PuntoEnergia, id: string) {
    const quote: Record<string, number> | undefined = p.perImpianto ?? p.perCategoria;
    return quote?.[id] ?? 0;
  }
  colore(id: string, indice: number) {
    if (!this.punti().some(p => p.perImpianto)) return ['#94c9ff', '#55c8af', '#d4a5ff'][indice];
    return impianti.find(impianto => impianto.nome === id)?.colore ?? `hsl(${indice * 137.5} 65% 68%)`;
  }
  dettaglio(p: PuntoEnergia, id: string) {
    return this.nome(id) + ': ' + this.numero.format(this.quota(p, id)) + ' kWh';
  }
  descrivi(p: PuntoEnergia) {
    const righe = [p.etichetta, 'Totale: ' + this.numero.format(p.kwh) + ' kWh'];
    if (this.impilato()) for (const id of this.gruppi()) {
      righe.push(this.dettaglio(p, id));
    }
    return righe.join('\n');
  }
  readonly massimo = computed(() => {
    const picco = Math.max(1, ...this.punti().map(punto => punto.kwh));
    const ordine = 10 ** Math.floor(Math.log10(picco));
    return Math.ceil(picco / ordine * 2) * ordine / 2;
  });
  readonly numero = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 1 });
}
