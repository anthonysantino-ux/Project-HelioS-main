import { impianti } from './impianti';
import { TestataInterna } from './componenti/testata-interna';
import { Component, computed, signal } from '@angular/core';
import type { AndamentoConsumiDemo } from '../previsione-consumi/dati-previsione-demo';
import { GraficoPrevisione, type SorgentePrevisione } from '../previsione-consumi/previsione-consumi';
import { creaDatiDemo } from './energia-globale-demo';
import type { Gruppo } from './energia-globale.service';

const categorieConsumi: readonly {
  gruppo: Gruppo;
  nome: string;
  colore: string;
  andamento: AndamentoConsumiDemo;
}[] = [
  {
    gruppo: 'soci', nome: 'Famiglie', colore: '#7edbff',
    andamento: {
      fineSettimana: 1.12,
      fase: 0,
      stagione: mese => 1 + 0.12 * Math.cos(mese * Math.PI / 6) + 0.18 * Math.cos(mese * Math.PI / 3),
    },
  },
  {
    gruppo: 'aziende', nome: 'Aziende', colore: '#f9cc75',
    andamento: {
      fineSettimana: 0.52,
      fase: 1.4,
      stagione: mese => (1 + 0.08 * Math.sin((mese - 2) * Math.PI / 6)) * (mese === 7 ? 0.76 : 1),
    },
  },
  {
    gruppo: 'enti', nome: 'Enti', colore: '#9ce7b2',
    andamento: {
      fineSettimana: 0.38,
      fase: 2.7,
      stagione: mese => 1 + 0.28 * Math.cos((mese - 0.5) * Math.PI / 6),
    },
  },
];

@Component({
  selector: 'app-previsione-interna',
  imports: [TestataInterna, GraficoPrevisione],
  template: `
    <main class="contenitore dashboard">
      <header appTestataInterna titolo="Previsione" descrizione="Consumi e produzione della comunità energetica"></header>
      <div class="grafici">
        @for (p of pannelli; track p.metrica) {
          <div>
            <div class="filtro">
              <label [for]="'vista-' + p.metrica">Vista {{ p.metrica }}</label>
              <select [id]="'vista-' + p.metrica" #vista [value]="p.scelta()" (change)="p.scelta.set(vista.value)">
                <option value="complessivo">Complessivo</option>
                <option value="segregato">Segregato</option>
                @for (serie of p.sorgenti; track serie.nome) {
                  <option [value]="serie.nome">{{ serie.nome }}</option>
                }
              </select>
            </div>
            <app-grafico-previsione [titolo]="p.titolo" [metrica]="p.metrica"
              [totale]="p.scelta() === 'complessivo'" [sorgenti]="p.visibili()"
              tema="dark" [riferimento]="riferimento" />
          </div>
        }
      </div>
    </main>
  `,
})
export class PrevisioneInterna {
  readonly riferimento = new Date();
  readonly consumi: SorgentePrevisione[] = categorieConsumi.map(({ gruppo, nome, colore, andamento }) => ({
    nome, colore, andamento,
    profilo: creaDatiDemo('consumi', gruppo, this.riferimento).profiloOrario.map(punto => ({
      ora: punto.ora, media_kwh: punto.mediaKwh,
    })),
  }));
  readonly produzione: SorgentePrevisione[] = impianti.map(({ nome, kwp, scartoOre, colore }, i) => ({
    nome, colore, impianto: { potenzaKwp: kwp, fase: i * 0.9 },
    profilo: Array.from({ length: 24 }, (_, ora) => {
      const luce = Math.max(0, Math.cos((ora + 0.5 - 12 - scartoOre) * Math.PI / 12));
      return { ora, media_kwh: kwp * 0.72 * luce ** 1.6 };
    }),
  }));
  readonly pannelli = ([
    { metrica: 'consumi', titolo: 'Consumi della comunit\u00e0', sorgenti: this.consumi },
    { metrica: 'produzione', titolo: 'Produzione degli impianti', sorgenti: this.produzione },
  ] as const).map(pannello => {
    const scelta = signal('complessivo');
    const visibili = computed(() => {
      const vista = scelta();
      if (vista === 'complessivo' || vista === 'segregato') return pannello.sorgenti;
      return pannello.sorgenti.filter(serie => serie.nome === vista);
    });
    return { ...pannello, scelta, visibili };
  });
}
