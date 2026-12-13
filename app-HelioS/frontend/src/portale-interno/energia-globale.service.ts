import { PortaleInternoService } from '../generated/helios/v1/helios_pb';
import { SessioneAccesso } from '../accesso/sessione-accesso';
import { createClient } from '@connectrpc/connect';
import { createGrpcWebTransport } from '@connectrpc/connect-web';
import { inject, Injectable } from '@angular/core';
import { from, of } from 'rxjs';
import { creaDatiDemo } from './energia-globale-demo';

export type Metrica = 'consumi' | 'produzione';
export const categorieEnergia = ['soci', 'aziende', 'enti'] as const;
export type Gruppo = typeof categorieEnergia[number];
export type Categoria = 'tutti' | Gruppo;
export type Ripartizione = Record<Gruppo, number>;

export interface ValoreEnergia {
  kwh: number;
  perCategoria?: Ripartizione;
  perImpianto?: Record<string, number>;
}

export interface EnergiaGlobale {
  giorni: (ValoreEnergia & { data: string })[];
  mesi: (ValoreEnergia & { mese: string })[];
  profiloOrario: { ora: number; mediaKwh: number; perImpianto?: Record<string, number> }[];
}

@Injectable({ providedIn: 'root' })
export class EnergiaGlobaleService {
  private readonly sessione = inject(SessioneAccesso);
  private readonly client = createClient(PortaleInternoService, createGrpcWebTransport({
    baseUrl: window.location.origin,
  }));

  produzionePrevista() {
    return from(this.client.leggiProduzionePrevista({}, {
      headers: this.sessione.intestazioni(), timeoutMs: 6000,
    }));
  }

  carica(metrica: Metrica, categoria: Categoria = 'tutti') {
    // Il backend gRPC non espone ancora l'energia globale: si mostrano i dati demo.
    const usaCategorie = metrica === 'consumi';
    return of({ dati: creaDatiDemo(metrica, usaCategorie ? categoria : 'tutti'), demo: true });
  }
}
