import { Component, inject } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';
import { provideRouter, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { ACCESSO, SessioneAccesso } from '../accesso/sessione-accesso';
import { Login } from '../accesso/login';
import { RegistroAccessi, RegistroAttivita } from './registro-attivita';
import { DashboardEnergia } from './dashboard-energia';
import { AnagraficaInterna } from './anagrafica-interna';
import { PrevisioneInterna } from './previsione-consumi-interna';

@Component({
  selector: 'app-root',
  imports: [RouterLink, RouterLinkActive, RouterOutlet, Login],
  template: `
    @if (sessione.account(); as account) {
    <header class="intestazione">
      <div class="contenitore barra">
        <a class="marchio" routerLink="/consumi"><span class="simbolo" aria-hidden="true">☀</span> HelioS</a>
        <span class="area">Area interna</span>
        <nav aria-label="Area interna">
          <a routerLink="/anagrafica" routerLinkActive="attivo" ariaCurrentWhenActive="page">Anagrafica</a>
          <a routerLink="/consumi" routerLinkActive="attivo" ariaCurrentWhenActive="page">Consumi</a>
          <a routerLink="/produzione" routerLinkActive="attivo" ariaCurrentWhenActive="page">Produzione</a>
          <a routerLink="/previsione" routerLinkActive="attivo" ariaCurrentWhenActive="page">Previsione</a>
        </nav>
        <span>{{ account.nome }}</span>
        <button class="esci" type="button" (click)="sessione.esci()">Esci</button>
      </div>
    </header>
    <router-outlet />
    <div class="accesso-attivita">
      <a routerLink="/attivita" routerLinkActive="attivo" ariaCurrentWhenActive="page">Attività</a>
    </div>
    } @else {
      <app-login (accesso)="registro.registraAccesso()" />
    }
  `,
})
class PortaleInterno {
  readonly sessione = inject(SessioneAccesso);
  readonly registro = inject(RegistroAccessi);
}

bootstrapApplication(PortaleInterno, {
  providers: [
    { provide: ACCESSO, useValue: {
      titolo: 'Accedi all’area interna',
      passwordDemo: 'interno-demo',
      account: [
        { utente: 'anna', nome: 'Anna' },
        { utente: 'luca', nome: 'Luca' },
        { utente: 'sara', nome: 'Sara' },
      ],
    } },
    provideRouter([
      { path: 'anagrafica', component: AnagraficaInterna, title: 'Anagrafica soci · HelioS' },
      { path: '', pathMatch: 'full', redirectTo: 'consumi' },
      { path: 'consumi', component: DashboardEnergia, data: { metrica: 'consumi' }, title: 'Consumi globali · HelioS' },
      { path: 'previsione', component: PrevisioneInterna, title: 'Previsione · HelioS' },
      { path: 'previsione-consumi', pathMatch: 'full', redirectTo: 'previsione' },
      { path: 'produzione', component: DashboardEnergia, data: { metrica: 'produzione' }, title: 'Produzione globale · HelioS' },
      { path: 'attivita', component: RegistroAttivita, title: 'Registro attività · HelioS' },
      { path: '**', redirectTo: 'consumi' },
    ]),
  ],
}).catch(console.error);
