export const minutiPerPasso = 5;
export const campioniPerOra = 60 / minutiPerPasso;

export function curvaOraria(valori: (number | null)[]): (number | null)[] {
  if (!valori.length) return [];
  const curva: (number | null)[] = Array((valori.length - 1) * campioniPerOra + 1).fill(null);
  let ora = 0;
  while (ora < valori.length) {
    const inizio = ora;
    const tratto: number[] = [];
    while (ora < valori.length && valori[ora] !== null) {
      tratto.push(valori[ora++]!);
    }
    if (tratto.length) {
      campionaTratto(tratto, curva, inizio * campioniPerOra);
    }
    ora++;
  }
  return curva;
}

function campionaTratto(valori: number[], curva: (number | null)[], inizio: number) {
  const ultimo = valori.length - 1;
  const delta = valori.slice(1).map((valore, i) => valore - valori[i]);
  const diagonale = valori.map((_, i) => i === 0 || i === ultimo ? 2 : 4);
  const pendenze = valori.map((_, i) => 3 * ((delta[i - 1] ?? 0) + (delta[i] ?? 0)));

  // Risolve il sistema tridiagonale della spline cubica naturale.
  for (let i = 1; i <= ultimo; i++) {
    diagonale[i] -= 1 / diagonale[i - 1];
    pendenze[i] -= pendenze[i - 1] / diagonale[i - 1];
  }
  pendenze[ultimo] /= diagonale[ultimo];
  for (let i = ultimo - 1; i >= 0; i--) {
    pendenze[i] = (pendenze[i] - pendenze[i + 1]) / diagonale[i];
  }

  // Limita le tangenti per evitare oscillazioni vicino a picchi e tratti piatti.
  const tangenti = pendenze.map((pendenza, i) => {
    const prima = delta[i - 1] ?? delta[i] ?? 0;
    const dopo = delta[i] ?? prima;
    if (prima * dopo <= 0 || pendenza * prima <= 0) return 0;
    return Math.sign(prima) * Math.min(Math.abs(pendenza), 3 * Math.abs(prima), 3 * Math.abs(dopo));
  });

  for (let i = 0; i < ultimo; i++) {
    for (let passo = 0; passo < campioniPerOra; passo++) {
      const t = passo / campioniPerOra;
      const u = 1 - t;
      curva[inizio + i * campioniPerOra + passo] =
        valori[i] + t * t * (3 - 2 * t) * delta[i]
        + t * u * (u * tangenti[i] - t * tangenti[i + 1]);
    }
  }
  curva[inizio + ultimo * campioniPerOra] = valori[ultimo];
}
