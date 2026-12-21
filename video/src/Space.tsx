import React, {useLayoutEffect, useMemo, useRef} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {ACT, IMPACTS, L, TL, camSpeed, clamp, easeOut, hash, impactEnv, lerp, noise1, palette, smooth} from './data';

const W = 1080;
const H = 1920;
const NS = 1100; // étoiles / poussières 3D
const NE = 260; // braises
const DEPTH = 40;

type Orb = {x: number; y: number; core: number; halo: number; heat: number};

export const orbAt = (t: number): Orb => {
	let x = W / 2, y = H * 0.5, core = 0, halo = 0, heat = 0;
	const fl = 0.75 + 0.25 * noise1(t * 7, 3);
	if (t > ACT.doubt - 0.6) {
		const a = smooth(ACT.doubt - 0.6, ACT.doubt + 2, t);
		core = 3.5 * a * fl; halo = 70 * a * fl; heat = 0;
	}
	if (t > ACT.rise) {
		const a = smooth(ACT.rise, ACT.burst, t);
		core = lerp(3.5, 9, a) * fl; halo = lerp(70, 220, a) * fl; heat = a * 0.6;
	}
	if (t > ACT.burst) {
		const p = impactEnv(t, 0.4);
		core = (12 + 10 * p) * fl; halo = (300 + 300 * p) * fl; heat = 0.85;
	}
	if (t > ACT.breath) {
		const a = smooth(ACT.breath, ACT.breath + 2.5, t);
		core = lerp(16, 7, a) * fl; halo = lerp(450, 170, a) * fl; heat = lerp(0.85, 0.55, a);
	}
	if (t > ACT.wake) {
		const a = smooth(ACT.wake, ACT.climax, t);
		core = lerp(7, 26, a) * fl; halo = lerp(170, 520, a) * fl; heat = lerp(0.55, 0.9, a);
	}
	if (t > ACT.climax) {
		const p = impactEnv(t, 0.4);
		core = (30 + 20 * p) * fl; halo = (600 + 300 * p) * fl; heat = 1;
	}
	if (t > ACT.pre) {
		const a = smooth(ACT.pre, ACT.fais, t);
		core = lerp(30, 14, a) * fl; halo = lerp(600, 260, a) * fl;
	}
	if (t > ACT.fais) {
		core = lerp(14, 40, smooth(ACT.fais, ACT.go, t)); halo = lerp(300, 700, smooth(ACT.fais, ACT.go, t));
	}
	if (t > ACT.go) {
		const k = t - ACT.go;
		const blast = Math.exp(-k / 0.5);
		const settle = smooth(0, 2.5, k);
		core = lerp(1400 * blast + 60, 110, settle) * (0.97 + 0.03 * fl);
		halo = lerp(2600, 850, settle);
		y = lerp(H * 0.5, H * 0.8, easeOut(k / 4));
		heat = 1.2;
	}
	if (t > ACT.fin) {
		y = lerp(H * 0.8, H * 0.72, smooth(ACT.fin, ACT.end, t));
	}
	return {x, y, core, halo, heat};
};

let grainCanvas: HTMLCanvasElement | null = null;
const toRgba = (rgb: string, a: number) => rgb.replace('rgb(', 'rgba(').replace(')', `,${a})`);

export const Space: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps, durationInFrames} = useVideoConfig();
	const ref = useRef<HTMLCanvasElement>(null);
	const t = frame / fps;
	const dpr = typeof window !== 'undefined' ? window.devicePixelRatio || 1 : 1;

	// Intégrale de la vitesse caméra (déterministe, indépendante de l'ordre de rendu)
	const camZ = useMemo(() => {
		const arr = new Float32Array(durationInFrames + 2);
		for (let i = 1; i < arr.length; i++) arr[i] = arr[i - 1] + camSpeed(i / fps) / fps;
		return arr;
	}, [durationInFrames, fps]);

	const stars = useMemo(
		() => Array.from({length: NS}, (_, i) => ({
			x: (hash(i * 3.1) * 2 - 1) * 9, y: (hash(i * 7.7) * 2 - 1) * 16, z: hash(i * 1.3) * DEPTH,
			s: 0.6 + hash(i * 9.1) * 1.8, tw: hash(i * 5.5) * 10, hue: hash(i * 2.2),
		})),
		[],
	);
	const embers = useMemo(
		() => Array.from({length: NE}, (_, i) => ({
			x: hash(i * 13.7 + 1) * W, sp: 60 + hash(i * 3.3 + 2) * 240, ph: hash(i * 8.1) * 100,
			s: 1 + hash(i * 4.4) * 3.5, wob: 20 + hash(i * 6.6) * 60, z: hash(i * 2.9),
		})),
		[],
	);

	useLayoutEffect(() => {
		const c = ref.current!;
		const ctx = c.getContext('2d')!;
		ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
		const pal = palette(t);
		const orb = orbAt(t);
		const imp = impactEnv(t, 0.18);

		// --- fond dégradé
		const g = ctx.createLinearGradient(0, 0, 0, H);
		g.addColorStop(0, pal.top);
		g.addColorStop(1, pal.bot);
		ctx.globalCompositeOperation = 'source-over';
		ctx.fillStyle = g;
		ctx.fillRect(0, 0, W, H);

		// --- brouillard volumétrique (3 nappes lentes)
		ctx.globalCompositeOperation = 'lighter';
		for (let k = 0; k < 4; k++) {
			const fx = W * (0.5 + 0.45 * Math.sin(t * 0.07 * (k + 1) + k * 2.1));
			const fy = H * (0.35 + 0.4 * Math.cos(t * 0.05 * (k + 1.3) + k));
			const r = 700 + 200 * k;
			const rg = ctx.createRadialGradient(fx, fy, 0, fx, fy, r);
			rg.addColorStop(0, toRgba(pal.glow, 0.05 * pal.gi + 0.015));
			rg.addColorStop(1, toRgba(pal.glow, 0));
			ctx.fillStyle = rg;
			ctx.fillRect(0, 0, W, H);
		}

		// --- rayons de lumière volumétriques (à partir du réveil)
		const rays = clamp(smooth(ACT.wake + 2, ACT.climax, t) * 0.7 + (t > ACT.go ? 0.6 : 0) - smooth(ACT.pre, ACT.fais, t) * 0.5 * (t < ACT.go ? 1 : 0)) + imp * 0.15 * (t > ACT.burst ? 1 : 0);
		if (rays > 0.01) {
			ctx.save();
			ctx.translate(orb.x, orb.y);
			ctx.rotate(t * 0.05);
			const n = 14;
			for (let i = 0; i < n; i++) {
				const a = (i / n) * Math.PI * 2 + 0.3 * Math.sin(t * 0.3 + i);
				const len = 2600;
				const wdt = 0.05 + 0.05 * hash(i * 9);
				const rg = ctx.createRadialGradient(0, 0, 0, 0, 0, len);
				const al = rays * (0.10 + 0.08 * Math.sin(t * 1.3 + i * 2.0));
				rg.addColorStop(0, toRgba(pal.glow, al));
				rg.addColorStop(1, toRgba(pal.glow, 0));
				ctx.fillStyle = rg;
				ctx.beginPath();
				ctx.moveTo(0, 0);
				ctx.lineTo(Math.cos(a - wdt) * len, Math.sin(a - wdt) * len);
				ctx.lineTo(Math.cos(a + wdt) * len, Math.sin(a + wdt) * len);
				ctx.closePath();
				ctx.fill();
			}
			ctx.restore();
		}

		// --- champ d'étoiles / poussières 3D avec traînées de vitesse
		const z0 = camZ[frame] ?? 0;
		const zPrev = camZ[Math.max(0, frame - 2)] ?? 0;
		const sp = camSpeed(t);
		const f = 520;
		// roulis : changement de direction
		const dirW = L(10).words.find((w) => w.w.startsWith('DIRECTION'));
		const roll = dirW ? -Math.PI / 2 * easeOut((t - dirW.s + 0.25) / 0.7) : 0;
		// chute (« tomber »)
		const tomb = L(5).words[L(5).words.length - 1];
		const fall = 7 * easeOut((t - tomb.s) / 0.9) + (t > tomb.s + 0.9 ? 0 : 0);
		const warm = clamp(smooth(ACT.rise, ACT.burst, t) * 0.8 + (t > ACT.burst ? 0.2 : 0));
		const cosr = Math.cos(roll), sinr = Math.sin(roll);
		const shakeX = noise1(t * 30, 1) * imp * 18, shakeY = noise1(t * 30, 2) * imp * 18;
		const streak = clamp((sp - 1.2) / 4);
		for (let i = 0; i < NS; i++) {
			const s = stars[i];
			let zr = (s.z - z0) % DEPTH;
			if (zr < 0) zr += DEPTH;
			zr += 0.3;
			let zp = (s.z - zPrev) % DEPTH;
			if (zp < 0) zp += DEPTH;
			zp += 0.3;
			let wy = s.y + fall;
			wy = ((wy + 16) % 32 + 32) % 32 - 16;
			const rx = s.x * cosr - wy * sinr, ry = s.x * sinr + wy * cosr;
			const px = W / 2 + (rx / zr) * f + shakeX, py = H / 2 + (ry / zr) * f + shakeY;
			if (px < -50 || px > W + 50 || py < -50 || py > H + 50) continue;
			const near = clamp(1 - zr / DEPTH);
			const tw = 0.6 + 0.4 * Math.sin(t * 2 + s.tw);
			const alpha = near * near * tw * (t < ACT.doubt - 0.6 ? smooth(0.2, 1.6, t) * 0.6 : 1);
			const size = s.s * (0.4 + near * 2.2);
			const cold = `rgba(${Math.round(lerp(170, 255, warm * s.hue))},${Math.round(lerp(195, 170, warm))},${Math.round(lerp(255, 90, warm))},${alpha})`;
			if (streak > 0.02 && zp > zr) {
				const qx = W / 2 + (rx / zp) * f + shakeX, qy = H / 2 + (ry / zp) * f + shakeY;
				ctx.strokeStyle = cold;
				ctx.lineWidth = size;
				ctx.beginPath();
				ctx.moveTo(px, py);
				ctx.lineTo(lerp(px, qx, 0.3 + streak * 2.5), lerp(py, qy, 0.3 + streak * 2.5));
				ctx.stroke();
			} else {
				ctx.fillStyle = cold;
				ctx.beginPath();
				ctx.arc(px, py, size, 0, Math.PI * 2);
				ctx.fill();
			}
		}

		// --- étoiles-rêves qui s'éteignent (« Combien de rêves… »)
		const l2 = L(2);
		if (t > l2.start - 1 && t < l2.end + 1.5) {
			const n = 26;
			for (let i = 0; i < n; i++) {
				const off = l2.start + 0.4 + (i / n) * (l2.dur - 0.2);
				const life = 1 - smooth(off, off + 0.35, t);
				const birth = smooth(l2.start - 1, l2.start, t);
				const a = life * birth;
				if (a <= 0.01) continue;
				const x = 120 + hash(i * 17.1) * 840, y = 180 + hash(i * 3.9) * 560;
				const r = 2 + hash(i * 5.1) * 3;
				const rg = ctx.createRadialGradient(x, y, 0, x, y, r * 9);
				rg.addColorStop(0, `rgba(220,235,255,${0.9 * a})`);
				rg.addColorStop(1, 'rgba(220,235,255,0)');
				ctx.fillStyle = rg;
				ctx.fillRect(x - r * 9, y - r * 9, r * 18, r * 18);
				// petite fumée quand elle s'éteint
				const sm = smooth(off, off + 0.6, t) * (1 - smooth(off + 0.6, off + 1.4, t));
				if (sm > 0) {
					ctx.fillStyle = `rgba(160,180,220,${0.12 * sm})`;
					ctx.beginPath();
					ctx.arc(x, y - 30 * smooth(off, off + 1.4, t), 10 + 20 * smooth(off, off + 1.4, t), 0, Math.PI * 2);
					ctx.fill();
				}
			}
		}

		// --- braises montantes (actes chauds)
		const emb = clamp(smooth(ACT.rise + 1, ACT.burst, t) * 0.6 + (t > ACT.burst ? 0.4 : 0) - smooth(ACT.breath, ACT.breath + 2, t) * 0.6 + smooth(ACT.wake, ACT.climax, t) * 0.6 - smooth(ACT.pre, ACT.fais, t) * 0.4 + (t > ACT.go ? 0.4 : 0));
		if (emb > 0.01) {
			for (let i = 0; i < NE; i++) {
				const e = embers[i];
				if (hash(i * 99.1) > emb) continue;
				const speedMul = 1 + sp * 0.25;
				const yy = H + 40 - ((t * e.sp * speedMul + e.ph * 37) % (H + 120));
				const xx = e.x + Math.sin(t * 1.3 + e.ph) * e.wob;
				const fl = 0.5 + 0.5 * Math.sin(t * 9 + e.ph * 3);
				const sz = e.s * (0.6 + e.z);
				const rg = ctx.createRadialGradient(xx, yy, 0, xx, yy, sz * 4);
				rg.addColorStop(0, `rgba(255,${Math.round(180 + 60 * fl)},${Math.round(90 + 60 * fl)},${0.9 * emb})`);
				rg.addColorStop(0.35, `rgba(255,120,30,${0.35 * emb})`);
				rg.addColorStop(1, 'rgba(255,80,0,0)');
				ctx.fillStyle = rg;
				ctx.fillRect(xx - sz * 4, yy - sz * 4, sz * 8, sz * 8);
			}
		}

		// --- l'étincelle / le soleil
		if (orb.halo > 1) {
			const warmCol = (a: number) => `rgba(255,${Math.round(lerp(235, 170, Math.min(1, orb.heat)))},${Math.round(lerp(255, 80, Math.min(1, orb.heat)))},${a})`;
			const coldCol = (a: number) => `rgba(170,200,255,${a})`;
			const col = orb.heat > 0.05 ? warmCol : coldCol;
			let rg = ctx.createRadialGradient(orb.x, orb.y, 0, orb.x, orb.y, orb.halo);
			rg.addColorStop(0, col(0.55));
			rg.addColorStop(0.25, col(0.18));
			rg.addColorStop(1, col(0));
			ctx.fillStyle = rg;
			ctx.fillRect(orb.x - orb.halo, orb.y - orb.halo, orb.halo * 2, orb.halo * 2);
			rg = ctx.createRadialGradient(orb.x, orb.y, 0, orb.x, orb.y, orb.core * 2.2);
			rg.addColorStop(0, 'rgba(255,255,255,1)');
			rg.addColorStop(0.45, col(0.9));
			rg.addColorStop(1, col(0));
			ctx.fillStyle = rg;
			ctx.beginPath();
			ctx.arc(orb.x, orb.y, orb.core * 2.2, 0, Math.PI * 2);
			ctx.fill();
			// reflet anamorphique horizontal
			const fl = Math.min(1, orb.core / 20);
			const lg = ctx.createLinearGradient(orb.x - W, 0, orb.x + W, 0);
			lg.addColorStop(0, col(0));
			lg.addColorStop(0.5, col(0.5 * fl));
			lg.addColorStop(1, col(0));
			ctx.fillStyle = lg;
			ctx.fillRect(0, orb.y - 2 - 3 * fl, W, 4 + 6 * fl);
		}

		// --- ondes de choc
		for (const [ti, force] of IMPACTS) {
			const k = t - ti;
			if (k < 0 || k > 1.2) continue;
			for (let r = 0; r < 2; r++) {
				const kk = k - r * 0.12;
				if (kk < 0) continue;
				const rad = easeOut(kk / 1.1) * 1500 * force;
				const al = (1 - kk / 1.1) * 0.55 * force;
				ctx.strokeStyle = toRgba(pal.acc, Math.max(0, al));
				ctx.lineWidth = 40 * (1 - kk / 1.1) + 2;
				ctx.beginPath();
				ctx.arc(orb.x, orb.y, rad, 0, Math.PI * 2);
				ctx.stroke();
			}
		}

		// --- grain filmique
		ctx.globalCompositeOperation = 'overlay';
		const gs = 192;
		const nimg = ctx.createImageData(gs, gs);
		let seed = frame * 9301 + 49297;
		for (let i = 0; i < gs * gs; i++) {
			seed = (seed * 9301 + 49297) % 233280;
			const v = (seed / 233280) * 255;
			nimg.data[i * 4] = v; nimg.data[i * 4 + 1] = v; nimg.data[i * 4 + 2] = v; nimg.data[i * 4 + 3] = 40;
		}
		if (!grainCanvas) {
			grainCanvas = document.createElement('canvas');
			grainCanvas.width = gs; grainCanvas.height = gs;
		}
		const tmp = grainCanvas;
		tmp.getContext('2d')!.putImageData(nimg, 0, 0);
		const pat = ctx.createPattern(tmp, 'repeat')!;
		ctx.fillStyle = pat;
		ctx.fillRect(0, 0, W, H);
		ctx.globalCompositeOperation = 'source-over';
	}, [frame, t, dpr, camZ, stars, embers]);

	return <canvas ref={ref} width={W * dpr} height={H * dpr} style={{position: 'absolute', inset: 0, width: W, height: H}} />;
};
