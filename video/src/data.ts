import tl from './timeline.json';

export type Word = {w: string; chunk: number; row: number; key: boolean; s: number; e: number};
export type Line = {id: number; act: string; int: number; text: string; start: number; end: number; dur: number; words: Word[]};

export const TL = tl as unknown as {fps: number; total: number; lines: Line[]};
export const LINES = TL.lines;
export const L = (id: number) => LINES[id];

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeOut = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
export const easeIn = (t: number) => Math.pow(clamp(t), 3);
export const easeInOut = (t: number) => {
	t = clamp(t);
	return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
export const backOut = (t: number, s = 1.70158) => {
	t = clamp(t) - 1;
	return t * t * ((s + 1) * t + s) + 1;
};
export const smooth = (e0: number, e1: number, x: number) => {
	const t = clamp((x - e0) / (e1 - e0));
	return t * t * (3 - 2 * t);
};

// Pseudo-aléatoire déterministe
export const hash = (n: number) => {
	const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
	return x - Math.floor(x);
};
export const noise1 = (t: number, seed = 0) => {
	const i = Math.floor(t);
	const f = t - i;
	const a = hash(i + seed * 101.3);
	const b = hash(i + 1 + seed * 101.3);
	const u = f * f * (3 - 2 * f);
	return (a + (b - a) * u) * 2 - 1;
};

// Bornes des actes
export const ACT = {
	hook: 0,
	doubt: L(1).start - 0.9,
	rise: L(4).start - 0.5,
	burst: L(8).start,
	breath: L(11).end + 0.2,
	wake: L(15).start - 0.25,
	climax: L(19).start,
	pre: L(20).end,
	fais: L(21).start,
	go: L(22).start,
	fin: L(23).start,
	end: TL.total,
};

// Impacts : (temps, force) — secousses caméra, flashs, ondes de choc
export const IMPACTS: [number, number][] = [
	[L(0).start, 1.0],
	[L(0).words[2].s, 0.6],
	[L(6).start, 0.8],
	[L(8).start, 1.0],
	[L(9).start, 1.0],
	[L(10).start, 1.0],
	[L(11).start, 0.7],
	[L(15).start, 0.6],
	[L(19).start, 1.0],
	[L(19).words.filter((w) => w.w.startsWith('JAMAIS'))[1]?.s ?? L(19).end - 0.6, 0.9],
	[L(21).start, 1.0],
	[L(22).start, 1.3],
];

// Couleurs (dégradé haut, bas, lueur) par repère temporel
type Pal = {top: string; bot: string; glow: string; gi: number; acc: string};
const P: [number, Pal][] = [
	[0, {top: '#000000', bot: '#05060a', glow: '#8aa0d0', gi: 0.15, acc: '#ff3b1f'}],
	[ACT.doubt, {top: '#03040a', bot: '#0b1430', glow: '#5a6a8a', gi: 0.25, acc: '#9fc3ff'}],
	[ACT.rise - 0.2, {top: '#05060f', bot: '#151230', glow: '#6a5a8a', gi: 0.3, acc: '#9fc3ff'}],
	[ACT.rise + 3, {top: '#0a0610', bot: '#2a1020', glow: '#ff8a2a', gi: 0.35, acc: '#ff8a2a'}],
	[ACT.burst - 0.4, {top: '#120408', bot: '#3a0c10', glow: '#ff5a1f', gi: 0.55, acc: '#ff7a00'}],
	[ACT.burst + 0.3, {top: '#1e0303', bot: '#5a1005', glow: '#ff3b1f', gi: 0.85, acc: '#ffb020'}],
	[ACT.breath - 0.3, {top: '#1a0505', bot: '#4a1208', glow: '#ff5a1f', gi: 0.6, acc: '#ffb020'}],
	[ACT.breath + 1.8, {top: '#0a0614', bot: '#2a1640', glow: '#ffc9a0', gi: 0.35, acc: '#ffd27a'}],
	[ACT.wake - 0.3, {top: '#0c0818', bot: '#3a1a30', glow: '#ffb070', gi: 0.45, acc: '#ffc23d'}],
	[ACT.wake + 3, {top: '#1a0a08', bot: '#6a2a08', glow: '#ffa030', gi: 0.7, acc: '#ffc23d'}],
	[ACT.climax, {top: '#2a0c02', bot: '#a03a00', glow: '#ffc23d', gi: 1.0, acc: '#ffe08a'}],
	[ACT.pre, {top: '#1a0802', bot: '#5a2004', glow: '#ff9a2a', gi: 0.7, acc: '#ffe08a'}],
	[ACT.go, {top: '#ff9a3a', bot: '#fff1c8', glow: '#ffffff', gi: 1.6, acc: '#ffffff'}],
	[ACT.go + 1.2, {top: '#1a1030', bot: '#c05a18', glow: '#ffd27a', gi: 1.2, acc: '#ffe9b0'}],
	[ACT.fin + 1.5, {top: '#140e28', bot: '#b85a20', glow: '#ffe0a0', gi: 1.1, acc: '#ffe9b0'}],
	[ACT.end, {top: '#0a0612', bot: '#401808', glow: '#ffb060', gi: 0.5, acc: '#ffe9b0'}],
];

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a: string, b: string, t: number) => {
	const A = hex(a), B = hex(b);
	return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',')})`;
};
export const mixRgb = mix;
export const palette = (t: number) => {
	let i = 0;
	while (i < P.length - 2 && t > P[i + 1][0]) i++;
	const [t0, a] = P[i];
	const [t1, b] = P[i + 1];
	const k = easeInOut((t - t0) / (t1 - t0));
	return {
		top: mix(a.top, b.top, k), bot: mix(a.bot, b.bot, k), glow: mix(a.glow, b.glow, k),
		gi: lerp(a.gi, b.gi, k), acc: mix(a.acc, b.acc, k), accHex: k < 0.5 ? a.acc : b.acc,
	};
};

export const impactEnv = (t: number, tau = 0.25) =>
	IMPACTS.reduce((s, [ti, f]) => (t >= ti ? s + f * Math.exp(-(t - ti) / tau) : s), 0);

// Vitesse de la caméra (avance dans le champ de particules)
export const camSpeed = (t: number) => {
	let v = 0.35;
	if (t > ACT.rise) v = lerp(0.35, 1.2, smooth(ACT.rise, ACT.burst, t));
	if (t > ACT.burst) v = 2.4;
	if (t > ACT.breath) v = lerp(2.4, 0.25, smooth(ACT.breath, ACT.breath + 2, t));
	if (t > ACT.wake) v = lerp(0.25, 3.2, smooth(ACT.wake, ACT.climax, t));
	if (t > L(18).start) v = lerp(v, 6, smooth(L(18).start, L(18).end, t));
	if (t > ACT.climax) v = 5;
	if (t > ACT.pre) v = lerp(5, 0.3, smooth(ACT.pre, ACT.fais, t));
	if (t > ACT.fais) v = 4;
	if (t > ACT.go) v = lerp(12, 0.6, smooth(ACT.go, ACT.go + 3, t));
	return v + impactEnv(t, 0.3) * 6;
};
