import { Component, inject } from '@angular/core';
import { rxResource } from '@angular/core/rxjs-interop';
import { AnagraficaService } from '../../anagrafica/anagrafica.service';

@Component({
  selector: 'app-anagrafica-personale',
  template: `
    <section class="storico">
      <h2>La mia scheda socio</h2>
      @if (api.demo) { <p>Dati dimostrativi</p> }
      @if (scheda.isLoading()) { <p role="status">Caricamento…</p> }
      @else if (scheda.error()) {
        <p role="alert">Impossibile caricare la scheda.</p><button (click)="scheda.reload()">Riprova</button>
      } @else if (scheda.value(); as s) {
        <dl>
          <div><dt>Codice socio</dt><dd>{{ s.id }}</dd></div>
          <div><dt>Nome</dt><dd>{{ s.nome || '—' }}</dd></div>
          <div><dt>Cognome</dt><dd>{{ s.cognome || '—' }}</dd></div>
          <div><dt>Denominazione</dt><dd>{{ s.denominazione || '—' }}</dd></div>
          <div><dt>Email</dt><dd>{{ s.email || '—' }}</dd></div>
          <div><dt>Telefono</dt><dd>{{ s.telefono || '—' }}</dd></div>
        </dl>
      } @else { <p>Nessuna scheda disponibile per questo socio.</p> }
    </section>`,
  styles: [`dl { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr)); gap:1rem; }
    dt { font-size:.85rem; } dd { margin:.25rem 0; font-weight:600; overflow-wrap:anywhere; }`],
})
export class AnagraficaPersonale {
  readonly api = inject(AnagraficaService);
  readonly scheda = rxResource({ stream: () => this.api.personale() });
}
