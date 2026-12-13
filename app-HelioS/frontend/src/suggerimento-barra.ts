import { Directive, ElementRef, inject, input } from '@angular/core';

@Directive({
  selector: '[suggerimentoBarra]',
  host: {
    '(pointerover)': 'mostraPerPuntatore($event)', '(pointerleave)': 'chiudi()',
    '(focus)': 'mostra()', '(blur)': 'chiudi()', '(keydown.escape)': 'chiudi()',
    '(window:resize)': 'chiudi()',
  },
})
export class SuggerimentoBarra {
  readonly suggerimentoBarra = input.required<string>();
  readonly temaBarra = input<'interno' | 'soci'>('soci');
  private readonly host = inject(ElementRef<HTMLElement>);
  private pannello?: HTMLElement;

  mostraPerPuntatore(evento: PointerEvent) {
    const segmento = evento.target instanceof Element
      ? evento.target.closest<HTMLElement>('[data-dettaglio-barra]') : null;
    this.mostra(segmento?.dataset['dettaglioBarra']);
  }

  mostra(testo = this.suggerimentoBarra()) {
    if (this.pannello?.textContent === testo) return;
    this.chiudi();
    const pannello = document.createElement('div');
    const interno = this.temaBarra() === 'interno';
    pannello.setAttribute('aria-hidden', 'true');
    pannello.textContent = testo;
    Object.assign(pannello.style, {
      position: 'fixed', zIndex: '1000', pointerEvents: 'none', whiteSpace: 'pre-line',
      maxWidth: 'min(22rem, calc(100vw - 16px))', maxHeight: '70vh', overflow: 'hidden',
      padding: '.6rem .85rem', borderRadius: '.65rem', font: '500 .85rem/1.5 system-ui',
      background: interno ? '#192b47' : '#f7fcfa', color: interno ? '#edf3ff' : '#164e40',
      border: '1px solid ' + (interno ? '#516989' : '#a6cbbd'), boxShadow: '0 4px 16px #10271e26',
    });
    document.body.appendChild(pannello);
    this.pannello = pannello;
    const r = this.host.nativeElement.getBoundingClientRect();
    pannello.style.left = Math.max(8, Math.min(innerWidth - pannello.offsetWidth - 8, r.left + (r.width - pannello.offsetWidth) / 2)) + 'px';
    pannello.style.top = Math.max(8, r.top >= pannello.offsetHeight + 8 ? r.top - pannello.offsetHeight - 6
      : Math.min(r.bottom + 6, innerHeight - pannello.offsetHeight - 8)) + 'px';
    document.addEventListener('scroll', this.chiudi, true);
  }

  readonly chiudi = () => {
    this.pannello?.remove();
    this.pannello = undefined;
    document.removeEventListener('scroll', this.chiudi, true);
  };

  ngOnDestroy() { this.chiudi(); }
}
