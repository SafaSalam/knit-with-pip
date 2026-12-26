/** Soft bell chimes, made on the fly so there are no sound files to download. */
let ctx: AudioContext | undefined;
let on = true;

export const setSound = (v: boolean) => {
  on = v;
};

export function ping(freq: number, delay = 0, volume = 0.11): void {
  if (!on || typeof AudioContext === 'undefined') return;
  ctx ??= new AudioContext();
  void ctx.resume();
  [1, 2.01, 3.9].forEach((partial, k) => {
    const osc = ctx!.createOscillator();
    const gain = ctx!.createGain();
    const t = ctx!.currentTime + delay;
    osc.frequency.value = freq * partial;
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(volume * [1, 0.33, 0.12][k], t + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + 1.3 - k * 0.35);
    osc.connect(gain).connect(ctx!.destination);
    osc.start(t);
    osc.stop(t + 1.4);
  });
}

export const run = (...freqs: number[]) => freqs.forEach((f, i) => ping(f, i * 0.09, 0.09));
export const moveNote = (i: number) => ping([523, 659, 784, 1047, 1319][i] ?? 523);
export const fanfare = () => run(523, 659, 784, 1047, 1319, 1568);
