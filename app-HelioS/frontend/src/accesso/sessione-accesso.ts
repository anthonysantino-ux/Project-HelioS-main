import { inject, Injectable, InjectionToken, signal } from '@angular/core';

export interface Account {
  utente: string;
  nome: string;
  socio?: string;
}

export interface ConfigurazioneAccesso {
  titolo: string;
  passwordDemo: string;
  account: Account[];
}

export const ACCESSO = new InjectionToken<ConfigurazioneAccesso>('Configurazione accesso');

@Injectable({ providedIn: 'root' })
export class SessioneAccesso {
  readonly config = inject(ACCESSO);
  private readonly sessione = signal<Account | null>(null);
  readonly account = this.sessione.asReadonly();

  intestazioni() {
    const account = this.account();
    return new Headers(account ? {
      Authorization: 'Basic ' + btoa(account.utente + ':' + this.config.passwordDemo),
    } : {});
  }

  entra(utente: string, password: string): void {
    const account = this.config.account.find(account => account.utente === utente);
    if (!account || password !== this.config.passwordDemo) throw new Error('Credenziali demo non valide.');
    this.sessione.set(account);
  }

  esci(): void {
    this.sessione.set(null);
  }
}
