import { Component, computed, input, signal } from '@angular/core';
import type { BaseSimulazione } from '../api/letture-e-consumi.service';
import { energia, euro, mese } from '../rendiconti-e-formati';

@Component({
  selector: 'app-simulatore',
  template: `
    <section class="storico">
      <h2>Confronto dei costi energetici</h2>
      <p>Il fornitore fattura l'energia prelevata. Al costo della componente energia si aggiunge la quota societaria
        e si sottrae il rimborso attribuito da Buby. Oneri, imposte e costi fissi di fornitura sono esclusi da entrambi gli scenari.</p>
      @if (grafico(); as g) {
        <article class="grafico">
          <header><h3>Risparmio con Buby</h3>
            <label>Periodo <select #periodo (change)="indice.set(periodo.selectedIndex)">
              @for (p of confronti(); track p.titolo) { <option>{{ p.titolo }}</option> }
            </select></label>
          </header>
          <div aria-live="polite">
            <p>{{ g.periodo.intervallo }}</p>
            @for (barra of g.barre; track barra.nome) {
              <div class="etichetta"><span>{{ barra.nome }}</span><strong>{{ euro.format(barra.valore / 100) }}</strong></div>
              <div class="traccia" aria-hidden="true"><span [style.width.%]="100 * abs(barra.valore) / g.scala"></span></div>
            }
            <p><strong>{{ g.saldo >= 0 ? 'Risparmio netto' : 'Maggior costo' }}
              {{ euro.format(abs(g.saldo) / 100) }}</strong></p>
          </div>
        </article>
      }
      <div class="periodi">
        @for (p of confronti(); track p.titolo) {
          <article><h3>{{ p.titolo }}</h3><p>{{ p.intervallo }}</p>
            <dl>
              <div><dt>Prelievo dalla rete</dt><dd>{{ energia.format(p.kwh) }} kWh</dd></div>
              <div><dt>Energia senza CER</dt><dd>{{ euro.format(p.rete / 100) }}</dd></div>
              <div><dt>Quote societarie</dt><dd>{{ euro.format(p.quote / 100) }}</dd></div>
              <div><dt>Rimborsi Buby</dt><dd>{{ euro.format(p.rimborsi / 100) }}</dd></div>
              <div><dt>Costo netto con Buby</dt><dd>{{ euro.format((p.rete + p.quote - p.rimborsi) / 100) }}</dd></div>
              <div><dt>{{ p.rimborsi >= p.quote ? 'Risparmio netto' : 'Maggior costo' }}</dt>
                <dd>{{ euro.format(abs(p.rimborsi - p.quote) / 100) }}</dd></div>
            </dl>
          </article>
        } @empty { <p>Nessun mese rendicontato dalla sottoscrizione.</p> }
      </div>
    </section>`,
  styles: [`.periodi {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1rem}
    article {padding:1rem;border:1px solid #cadcd5;border-radius:1rem} h3,dd {font-weight:650}
    dl div {display:flex;justify-content:space-between;gap:.6rem;padding:.45rem 0} dl div:last-child {border-top:1px solid #cadcd5}
    dd {margin:0;text-align:right}
    .grafico {margin:1rem 0}
    .grafico header,.etichetta {display:flex;align-items:center;justify-content:space-between;gap:.75rem;flex-wrap:wrap}
    .grafico select {padding:.35rem;border:1px solid #9db4aa;border-radius:.4rem}
    .traccia {height:.75rem;background:#e7efeb;border-radius:1rem;overflow:hidden;margin:.3rem 0 1rem}
    .traccia span {display:block;height:100%;background:#25735a}
    .traccia:first-of-type span {background:#587568}`],
})
export class Simulatore {
  readonly base = input.required<BaseSimulazione>();
  readonly energia = energia;
  readonly euro = euro;
  readonly abs = Math.abs;
  readonly indice = signal(0);
  readonly grafico = computed(() => {
    const periodo = this.confronti()[this.indice()];
    if (!periodo) return null;
    const barre = [
      { nome: 'Rimborsi Buby', valore: periodo.rimborsi },
      { nome: 'Quote societarie', valore: periodo.quote },
    ];
    return { periodo, barre, saldo: periodo.rimborsi - periodo.quote,
      scala: Math.max(1, Math.abs(periodo.rimborsi), Math.abs(periodo.quote)) };
  });
  readonly confronti = computed(() => {
    const storico = this.base().mesi;
    if (!storico.length) return [];
    return [
      { titolo: 'Ultimo mese', mesi: storico.slice(-1) },
      { titolo: 'Ultimi 12 mesi', mesi: storico.slice(-12) },
      { titolo: 'Dalla sottoscrizione', mesi: storico },
    ].map(({ titolo, mesi }) => ({
      titolo, intervallo: mesi.length === 1 ? mese(mesi[0].mese) : mese(mesi[0].mese) + ' - ' + mese(mesi[mesi.length - 1].mese),
      kwh: mesi.reduce((v, m) => v + m.prelievo, 0),
      rete: mesi.reduce((v, m) => v + Math.round(100 * m.prelievo * m.prezzo_kwh), 0),
      quote: Math.round(mesi.reduce((v, m) => v + (m.quota_mese_eur ?? m.quota_annua_eur! / 12), 0) * 100),
      rimborsi: mesi.reduce((v, m) => v + Math.round(100 * m.rimborso_buby_eur), 0),
    }));
  });
}
