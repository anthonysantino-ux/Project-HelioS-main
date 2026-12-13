import { DatePipe } from '@angular/common';
import { Component, inject, Injectable, signal } from '@angular/core';
import { SessioneAccesso } from '../accesso/sessione-accesso';

interface Evento {
  id: string;
  data: string;
  utente: string;
  azione: 'Accesso' | 'Nota aggiornata';
  prima?: string;
  dopo?: string;
}

interface Registro {
  nota: string;
  ultimoAccesso?: Evento;
  eventi: Evento[];
}

const chiave = 'helios.interno.registro-demo.v1';

function leggiRegistro(): Registro {
  try {
    const registro = JSON.parse(localStorage.getItem(chiave) ?? 'null') as Registro | null;
    if (registro && typeof registro.nota === 'string' && Array.isArray(registro.eventi)) return registro;
  } catch {
    // Il registro rimane utilizzabile in memoria quando lo storage è indisponibile.
  }
  return { nota: '', eventi: [] };
}

@Injectable({ providedIn: 'root' })
export class RegistroAccessi {
  private readonly sessione = inject(SessioneAccesso);
  private readonly dati = signal(leggiRegistro());
  readonly registro = this.dati.asReadonly();
  readonly soloMemoria = signal(false);

  registraAccesso() {
    this.registra('Accesso');
  }

  aggiornaNota(nota: string) {
    this.registra('Nota aggiornata', nota.trim().slice(0, 500));
  }

  private registra(azione: Evento['azione'], nota?: string) {
    const account = this.sessione.account();
    if (!account) return;
    const corrente = this.soloMemoria() ? this.dati() : leggiRegistro();
    if (nota === corrente.nota) return;

    const evento: Evento = {
      id: crypto.randomUUID(),
      data: new Date().toISOString(),
      utente: account.utente,
      azione,
      ...(nota === undefined ? {} : { prima: corrente.nota, dopo: nota }),
    };
    const aggiornato: Registro = {
      nota: nota ?? corrente.nota,
      ultimoAccesso: azione === 'Accesso' ? evento : corrente.ultimoAccesso,
      eventi: [evento, ...corrente.eventi].slice(0, 100),
    };
    this.dati.set(aggiornato);
    try {
      localStorage.setItem(chiave, JSON.stringify(aggiornato));
      this.soloMemoria.set(false);
    } catch {
      this.soloMemoria.set(true);
    }
  }
}

@Component({
  selector: 'app-registro-attivita',
  imports: [DatePipe],
  template: `
    <main class="contenitore dashboard">
      <section class="scheda p-5!">
        <h1>Registro attività</h1>
        <p>Storico demo di questo browser, fino a 100 eventi.</p>
        @if (servizio.soloMemoria()) { <p role="status">Salvataggio locale indisponibile. Il registro è in memoria.</p> }
        @if (servizio.registro().ultimoAccesso; as ultimo) {
          <p>Ultimo accesso <strong>{{ ultimo.utente }}</strong> · {{ ultimo.data | date:'dd/MM/yyyy HH:mm:ss' }}</p>
        }
        <form class="grid max-w-[38rem] gap-2" (submit)="salva($event, nota)">
          <label for="nota-operativa">Nota operativa demo</label>
          <textarea id="nota-operativa" #nota class="p-2 [font:inherit]" rows="3" maxlength="500" [value]="servizio.registro().nota"></textarea>
          <button type="submit" class="justify-self-start">Salva nota</button>
        </form>
        <h2>Accessi e modifiche</h2>
        <ul>
          @for (evento of servizio.registro().eventi; track evento.id) {
            <li class="my-3 wrap-anywhere whitespace-pre-wrap">
              <time [attr.datetime]="evento.data">{{ evento.data | date:'dd/MM/yyyy HH:mm:ss' }}</time>
              · <strong>{{ evento.utente }}</strong> · {{ evento.azione }}
              @if (evento.azione === 'Nota aggiornata') {
                <div>Prima: {{ evento.prima || '(vuota)' }}</div>
                <div>Dopo: {{ evento.dopo || '(vuota)' }}</div>
              }
            </li>
          }
        </ul>
      </section>
    </main>
  `,
})
export class RegistroAttivita {
  readonly servizio = inject(RegistroAccessi);

  salva(evento: Event, nota: HTMLTextAreaElement) {
    evento.preventDefault();
    this.servizio.aggiornaNota(nota.value);
    nota.value = this.servizio.registro().nota;
  }
}
