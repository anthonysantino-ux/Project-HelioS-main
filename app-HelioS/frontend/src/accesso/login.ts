import { Component, inject, output, signal } from '@angular/core';
import { SessioneAccesso } from './sessione-accesso';

@Component({
  selector: 'app-login',
  template: `
    <main class="accesso">
      <form (submit)="entra($event, utente.value, password.value)" aria-labelledby="titolo-accesso">
        <h1 id="titolo-accesso">{{ sessione.config.titolo }}</h1>
        <label>Nome utente <input #utente name="utente" autocomplete="username" required></label>
        <label>Password <input #password name="password" type="password" autocomplete="current-password" required></label>
        <button type="submit" [disabled]="inCorso()">{{ inCorso() ? 'Verifica in corso…' : 'Accedi' }}</button>
        @if (errore()) { <p role="alert">{{ errore() }}</p> }
        <aside>
          <h2>Account di prova</h2>
          <ul>
            @for (account of sessione.config.account; track account.utente) {
              <li>{{ account.nome }} <code>{{ account.utente }}</code></li>
            }
          </ul>
          <p>Password per tutti gli account demo <code>{{ sessione.config.passwordDemo }}</code>.</p>
          <p>Accesso dimostrativo locale.</p>
        </aside>
      </form>
    </main>
  `,
  styles: `
    @reference "tailwindcss";

    .accesso { @apply box-border grid min-h-dvh place-items-center p-4; }
    form {
      @apply scheme-light box-border w-[min(100%,28rem)] rounded-2xl border border-[#cbd5df];
      @apply bg-white p-[clamp(1rem,5vw,2rem)] text-[#152635];
    }
    h1 { @apply mx-0 mt-0 mb-5 text-[1.6rem]; }
    label { @apply mb-[.85rem] grid gap-[.35rem]; }
    input { @apply rounded-[.4rem] border border-[#64748b] p-[.6rem] [font:inherit]; }
    button { @apply rounded-[.4rem] bg-[#175941] px-4 py-[.65rem] text-white [border:0] [font:inherit]; }
    aside { @apply mt-5 border-t border-t-[#cbd5df] pt-3 text-[.9rem]; }
    h2 { @apply text-[1rem]; }
    ul { @apply ps-5; }
    code { @apply font-semibold; }
    [role=alert] { @apply text-[#a52020]; }
  `,
})
export class Login {
  readonly sessione = inject(SessioneAccesso);
  readonly accesso = output<void>();
  readonly inCorso = signal(false);
  readonly errore = signal('');

  async entra(evento: Event, utente: string, password: string) {
    evento.preventDefault();
    if (this.inCorso()) return;
    this.inCorso.set(true);
    this.errore.set('');
    try {
      await this.sessione.entra(utente.trim(), password);
      this.accesso.emit();
    } catch (errore) {
      this.errore.set(errore instanceof Error ? errore.message : 'Accesso non riuscito.');
    } finally {
      this.inCorso.set(false);
    }
  }
}
