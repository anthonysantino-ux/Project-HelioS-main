import { bootstrapApplication } from '@angular/platform-browser';
import { provideOptimus } from '@openng/optimus-ui/config';
import Aura from '@openng/optimus-ui-themes/aura';
import { Component, inject } from '@angular/core';
import { ACCESSO, SessioneAccesso } from '../accesso/sessione-accesso';
import { Login } from '../accesso/login';
import { AreaSocio } from './area-socio';

@Component({
  selector: 'app-root',
  imports: [AreaSocio, Login],
  template: `
    @if (sessione.account()?.socio; as socio) {
      <app-area-socio [socioId]="socio" />
    } @else {
      <app-login />
    }
  `,
})
class PortaleSoci {
  readonly sessione = inject(SessioneAccesso);
}

bootstrapApplication(PortaleSoci, {
  providers: [
    { provide: ACCESSO, useValue: {
      titolo: 'Accedi a Buby Green',
      passwordDemo: 'soci-demo',
      account: [
        { utente: 'impresa', nome: 'Impresa', socio: 'SOC001' },
        { utente: 'famiglia', nome: 'Famiglia', socio: 'SOC002' },
        { utente: 'ente', nome: 'Ente', socio: 'SOC010' },
      ],
    } },
    provideOptimus({ theme: { preset: Aura, options: { darkModeSelector: false } } }),
  ],
}).catch(console.error);
