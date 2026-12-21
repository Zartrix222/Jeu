import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {ACT, L, LINES, Line, Word, backOut, clamp, easeIn, easeInOut, easeOut, hash, impactEnv, lerp, noise1, palette, smooth} from './data';

const ANTON = 'Anton, Impact, sans-serif';
const SERIF = '"Playfair Display", Georgia, serif';

type Style = 'calm' | 'firm' | 'shout' | 'wake' | 'hook';
const styleOf = (l: Line): Style => {
	if (l.id === 0) return 'hook';
	if ([6, 8, 9, 10, 19, 21, 22].includes(l.id)) return 'shout';
	if ([15, 16, 17, 18].includes(l.id)) return 'wake';
	if ([4, 5, 7, 11, 20].includes(l.id)) return 'firm';
	return 'calm';
};

// Taille d'une rangée pour remplir la largeur (approximation de la chasse des polices)
const fit = (row: string, st: Style) => {
	const n = row.length;
	if (st === 'calm') return Math.min(126, 960 / (n * 0.43));
	if (st === 'firm') return Math.min(200, 940 / (n * 0.56));
	if (st === 'wake') return Math.min(290, 940 / (n * 0.6));
	return Math.min(st === 'hook' ? 290 : 320, 940 / (n * 0.6));
};

const chunksOf = (l: Line) => {
	const res: Word[][][] = [];
	for (const w of l.words) {
		res[w.chunk] = res[w.chunk] || [];
		res[w.chunk][w.row] = res[w.chunk][w.row] || [];
		res[w.chunk][w.row].push(w);
	}
	return res;
};

// ---------------------------------------------------------------- mot
const WordEl: React.FC<{w: Word; st: Style; t: number; size: number; l: Line; acc: string; rowIdx: number}> = ({w, st, t, size, l, acc, rowIdx}) => {
	const k = t - w.s;
	const active = t >= w.s - 0.02 && t < w.e + 0.08;
	let style: React.CSSProperties = {display: 'inline-block', whiteSpace: 'pre', margin: `0 ${size * 0.13}px`};
	const appear = k + 0.06;
	if (st === 'calm') {
		const p = easeOut(appear / 0.55);
		style = {
			...style,
			opacity: p,
			filter: `blur(${(1 - p) * 14}px)`,
			transform: `translateY(${(1 - p) * 26}px) scale(${lerp(0.94, 1, p)})`,
			color: w.key ? acc : active ? '#ffffff' : 'rgba(232,236,250,0.9)',
			fontWeight: w.key ? 800 : 600,
			textShadow: w.key ? `0 0 ${18 + (active ? 20 : 0)}px ${acc}, 0 3px 16px rgba(0,0,0,0.8)` : active ? '0 0 22px rgba(255,255,255,0.55), 0 3px 18px rgba(0,0,0,0.7)' : '0 3px 22px rgba(0,0,0,0.75)',
		};
	} else {
		const dur = st === 'firm' ? 0.14 : 0.1;
		const p = clamp(appear / dur);
		const s = lerp(st === 'firm' ? 1.45 : 1.7, 1, backOut(p, 1.8));
		let extra = '';
		// métaphores mot à mot
		if (l.id === 15 && w.w.startsWith('RELÈVE')) {
			const q = backOut(clamp((k + 0.05) / 0.55), 1.4);
			extra = ` rotateX(${lerp(88, 0, q)}deg)`;
		}
		if (l.id === 10 && w.w.startsWith('DIRECTION')) {
			const q = backOut(clamp((k + 0.05) / 0.5), 1.6);
			extra = ` rotateZ(${lerp(-90, 0, q)}deg)`;
		}
		style = {
			...style,
			opacity: Math.min(1, p * 1.6),
			transform: `scale(${s})${extra}`,
			transformOrigin: l.id === 15 ? '50% 90%' : '50% 50%',
			filter: p < 1 ? `blur(${(1 - p) * 10}px)` : undefined,
			color: `var(--wc, ${w.key ? acc : '#ffffff'})`,
			backgroundImage: w.key ? 'var(--wbgk, none)' : 'var(--wbg, none)',
			WebkitBackgroundClip: 'text',
			backgroundClip: 'text',
			padding: '0.18em 0.04em 0.06em',
			margin: `-0.18em ${size * 0.13 - size * 0.04}px -0.06em`,
		};
	}
	return <span style={style}>{w.w}</span>;
};

// ---------------------------------------------------------------- rangée extrudée (fausse 3D empilée, nette)
const V = (o: Record<string, string>) => o as unknown as React.CSSProperties;
const Extruded: React.FC<{children: React.ReactNode; size: number; depth: number; front: string; frontKey: string; side: string; ab: number; glow: string}> = ({children, size, depth, front, frontKey, side, ab, glow}) => {
	const layers = 9;
	const d = size / 110;
	return (
		<div style={{position: 'relative', lineHeight: 1.02, fontSize: size}}>
			<div style={{visibility: 'hidden'}}>{children}</div>
			<div style={{position: 'absolute', inset: 0, transform: `translate(${layers * d * 0.9}px, ${layers * d * 1.6}px)`, ...V({'--wc': 'rgba(0,0,0,0.8)'}), filter: `blur(${size / 18}px)`}}>{children}</div>
			{Array.from({length: layers}, (_, i) => (
				<div key={i} style={{position: 'absolute', inset: 0, transform: `translate(${(layers - i) * d * 0.5}px, ${(layers - i) * d}px)`, ...V({'--wc': side}), filter: `brightness(${0.35 + (i / layers) * 0.9})`}}>
					{children}
				</div>
			))}
			{ab > 0.05 && (
				<>
					<div style={{position: 'absolute', inset: 0, transform: `translate(${-ab * 7}px, 0)`, ...V({'--wc': '#ff2040'}), mixBlendMode: 'screen', opacity: 0.6 * Math.min(1, ab)}}>{children}</div>
					<div style={{position: 'absolute', inset: 0, transform: `translate(${ab * 7}px, 0)`, ...V({'--wc': '#20e0ff'}), mixBlendMode: 'screen', opacity: 0.6 * Math.min(1, ab)}}>{children}</div>
				</>
			)}
			<div style={{position: 'absolute', inset: 0, ...V({'--wc': 'transparent', '--wbg': front, '--wbgk': frontKey}), filter: `drop-shadow(0 0 ${size / 9}px ${glow})`}}>
				{children}
			</div>
		</div>
	);
};

// ---------------------------------------------------------------- éclats (« TE MENT » se brise)
const Shards: React.FC<{children: React.ReactNode; k: number; w: number; h: number; seed: number}> = ({children, k, w, h, seed}) => {
	const cols = 7, rows = 3;
	const out: React.ReactNode[] = [];
	for (let r = 0; r < rows; r++) {
		for (let c = 0; c < cols; c++) {
			for (let tri = 0; tri < 2; tri++) {
				const id = (r * cols + c) * 2 + tri + seed * 100;
				const x0 = (c / cols) * 100, x1 = ((c + 1) / cols) * 100, y0 = (r / rows) * 100, y1 = ((r + 1) / rows) * 100;
				const jx = (hash(id) - 0.5) * 6, jy = (hash(id + 3) - 0.5) * 10;
				const poly = tri === 0 ? `${x0}% ${y0}%, ${x1 + jx}% ${y0}%, ${x0}% ${y1 + jy}%` : `${x1 + jx}% ${y0}%, ${x1}% ${y1}%, ${x0}% ${y1 + jy}%`;
				const cx = (x0 + x1) / 2 / 100 - 0.5, cy = (y0 + y1) / 2 / 100 - 0.5;
				const e = easeOut(k / 1.0);
				const tx = (cx * 2 + (hash(id + 7) - 0.5)) * w * 1.1 * e;
				const ty = (cy * 2 + (hash(id + 9) - 0.5) + 0.6 * k * k) * h * 2.2 * e;
				const tz = (hash(id + 11) * 900 - 200) * e;
				const rot = (hash(id + 13) - 0.5) * 720 * e;
				out.push(
					<div key={id} style={{position: 'absolute', inset: 0, clipPath: `polygon(${poly})`, transform: `translate3d(${tx}px, ${ty}px, ${tz}px) rotate3d(${hash(id + 1)}, ${hash(id + 2)}, 0.3, ${rot}deg)`, opacity: 1 - smooth(0.4, 1.0, k)}}>
						{children}
					</div>,
				);
			}
		}
	}
	return <div style={{position: 'relative', transformStyle: 'preserve-3d'}}><div style={{visibility: 'hidden'}}>{children}</div>{out}</div>;
};

// ---------------------------------------------------------------- réplique
const LineView: React.FC<{l: Line; t: number}> = ({l, t}) => {
	const st = styleOf(l);
	const next = LINES[l.id + 1];
	const pal = palette(t);
	const acc = st === 'calm' ? pal.acc : l.act === 'burst' ? '#ffcf3a' : st === 'wake' || l.act === 'climax' ? '#ffd65a' : pal.acc;
	const holdEnd = next ? Math.min(next.start - 0.06, l.end + 1.4) : l.end + 3.2;
	if (t < l.words[0].s - 0.3 || t > holdEnd) return null;
	const chunks = chunksOf(l);
	// chunk visible
	let ci = 0;
	for (let i = 0; i < chunks.length; i++) if (t >= chunks[i][0][0].s - 0.12) ci = i;
	const chunk = chunks[ci];
	const chunkEnd = ci + 1 < chunks.length ? chunks[ci + 1][0][0].s - 0.12 : holdEnd;
	const chunkStart = chunk[0][0].s - 0.12;
	const lastW = chunk[chunk.length - 1][chunk[chunk.length - 1].length - 1];
	const exitK = clamp((t - (chunkEnd - 0.28)) / 0.28);
	const imp = impactEnv(t, 0.15);

	// sortie de bloc
	let exit = '';
	let exitOp = 1;
	let exitBlur = 0;
	if (st === 'calm') {
		exitOp = 1 - easeIn(exitK);
		exitBlur = exitK * 12;
		exit = `translateY(${-exitK * 40}px)`;
	} else if (st === 'shout' || st === 'wake') {
		// on traverse le texte : il fonce vers la caméra
		exit = `translateZ(${easeIn(exitK) * 900}px)`;
		exitOp = 1 - smooth(0.3, 1, exitK);
		exitBlur = exitK * 8;
	} else {
		exitOp = 1 - easeIn(exitK);
		exit = `scale(${1 + exitK * 0.15})`;
		exitBlur = exitK * 10;
	}

	// métaphores au niveau du bloc
	let blockT = '';
	if (l.id === 5) {
		const tw = l.words[l.words.length - 1];
		const k = clamp((t - tw.s - 0.35) / 0.75);
		blockT = `translateY(${easeIn(k) * 1100}px) rotateX(${easeIn(k) * 70}deg)`;
		exitOp *= 1 - smooth(0.6, 1, k);
	}
	if (l.id === 10) {
		const dw = l.words.find((w) => w.w.startsWith('DIRECTION'))!;
		const k = clamp((t - dw.s) / 0.6);
		blockT = `rotateZ(${Math.sin(k * Math.PI) * 6}deg)`;
	}
	if (l.id === 22 || l.id === 21) {
		const k = clamp((t - l.start) / 1.6);
		blockT = `scale(${lerp(1, 1.08, easeOut(k))})`;
	}

	// poussée lente de caméra sur le bloc
	const push = lerp(0.97, 1.03, clamp((t - chunkStart) / Math.max(0.5, chunkEnd - chunkStart)));
	// rotation 3D légère pour révéler l'extrusion
	const ry = noise1(t * 0.6, l.id) * (st === 'shout' ? 14 : 6);
	const rx = noise1(t * 0.5, l.id + 9) * (st === 'shout' ? 10 : 4);

	const rowsEl = chunk.map((row, ri) => {
		const rowText = row.map((w) => w.w).join(' ');
		const size = l.id === 22 ? 172 : fit(rowText, st);
		const words = row.map((w) => (t >= w.s - 0.08 ? <WordEl key={w.s} w={w} st={st} t={t} size={size} l={l} acc={acc} rowIdx={ri} /> : <span key={w.s} style={{display: 'inline-block', whiteSpace: 'pre', margin: `0 ${size * 0.13}px`, opacity: 0}}>{w.w}</span>));
		const base: React.CSSProperties = {whiteSpace: 'nowrap', fontSize: size, lineHeight: st === 'calm' ? 1.18 : 1.0, textAlign: 'center'};
		if (st === 'calm') return <div key={ri} style={{...base, fontFamily: SERIF, fontStyle: 'italic'}}>{words}</div>;
		const isShout = st === 'shout' || st === 'wake' || st === 'hook';
		const fire = l.id === 22
			? 'linear-gradient(180deg, #fff3c0 0%, #ffb020 40%, #ff5a0a 75%, #c0200a 100%)'
			: l.act === 'burst' || l.id === 6
			? 'linear-gradient(180deg, #fff6d8 0%, #ffd060 35%, #ff7a1a 70%, #e0300a 100%)'
			: l.act === 'climax' || st === 'wake'
				? 'linear-gradient(180deg, #ffffff 0%, #fff0b0 30%, #ffc23d 65%, #ff8a10 100%)'
				: st === 'hook' && ri === 1
					? 'linear-gradient(180deg, #ff6a50 0%, #ff2a1a 55%, #a00a0a 100%)'
					: 'linear-gradient(180deg, #ffffff 0%, #dfe6f5 60%, #9aa6c0 100%)';
		const side = l.id === 22 || l.id === 21 ? '#3a1002' : st === 'hook' ? (ri === 1 ? '#3a0505' : '#1a1f2a') : l.act === 'burst' ? '#5a1205' : '#6a2a05';
		if (!isShout) {
			return (
				<div key={ri} style={{...base, fontFamily: ANTON, textTransform: 'uppercase', letterSpacing: 1, textShadow: '0 6px 30px rgba(0,0,0,0.65)'}}>
					{words}
				</div>
			);
		}
		return (
			<div key={ri} style={{...base, fontFamily: ANTON, textTransform: 'uppercase', letterSpacing: 2}}>
				<Extruded frontKey={l.id === 22 || ri === 0 && st === 'hook' ? fire : 'linear-gradient(180deg, #fffbe0 0%, #ffe066 40%, #ffb000 75%, #ff7000 100%)'} size={size} depth={st === 'hook' ? 3 : 4} front={fire} side={side} ab={imp} glow={st === 'hook' && ri === 1 ? 'rgba(255,40,20,0.6)' : 'rgba(255,170,60,0.45)'}>
					{words}
				</Extruded>
			</div>
		);
	});

	let content: React.ReactNode = rowsEl;
	if (st === 'hook') {
		const k = t - (l.end + 0.12);
		const crack = l.words[3].s;
		const shake = t > crack ? noise1(t * 40, 5) * 6 * (1 - smooth(crack, crack + 0.5, t)) : 0;
		const block = <div style={{transform: `translateX(${shake}px)`}}>{rowsEl}</div>;
		content = k > 0 ? <Shards k={k} w={900} h={500} seed={1}>{block}</Shards> : block;
		exitOp = 1;
		exit = '';
	}

	return (
		<div
			style={{
				position: 'absolute', left: 0, right: 0, top: st === 'calm' ? 640 : 560, height: 760,
				display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
				transformStyle: 'preserve-3d',
				transform: `${exit} ${blockT} scale(${push}) rotateX(${rx}deg) rotateY(${ry}deg)`,
				opacity: exitOp, filter: exitBlur > 0.2 ? `blur(${exitBlur}px)` : undefined,
			}}
		>
			{content}
		</div>
	);
};

// ---------------------------------------------------------------- cercle parfait qui se brise (réplique 3)
const PerfectCircle: React.FC<{t: number}> = ({t}) => {
	const l = L(3);
	const pw = l.words.find((w) => w.w.startsWith('parfait'))!;
	const brk = l.words.find((w) => w.w.startsWith('pour'))!.s;
	if (t < pw.s - 0.1 || t > l.end + 1.6) return null;
	const draw = easeInOut((t - pw.s + 0.1) / 0.8);
	const kb = Math.max(0, t - brk);
	const R = 400;
	const segs = 9;
	const circ = 2 * Math.PI * R;
	const arcs = Array.from({length: segs}, (_, i) => {
		const a0 = (i / segs) * Math.PI * 2 - Math.PI / 2;
		const a1 = ((i + 1) / segs) * Math.PI * 2 - Math.PI / 2 - (kb > 0 ? 0.02 : 0);
		const d = `M ${540 + R * Math.cos(a0)} ${960 + R * Math.sin(a0)} A ${R} ${R} 0 0 1 ${540 + R * Math.cos(a1)} ${960 + R * Math.sin(a1)}`;
		const e = easeIn(kb / 1.4);
		const mid = (a0 + a1) / 2;
		const tx = Math.cos(mid) * 120 * e + (hash(i) - 0.5) * 200 * e;
		const ty = Math.sin(mid) * 60 * e + 1400 * e * e;
		const rot = (hash(i + 4) - 0.5) * 140 * e;
		return <path key={i} d={d} transform={`translate(${tx} ${ty}) rotate(${rot} 540 960)`} />;
	});
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
			<defs>
				<filter id="gl"><feGaussianBlur stdDeviation="6" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
			</defs>
			<g fill="none" stroke="#ffe2a0" strokeWidth={5} strokeLinecap="round" filter="url(#gl)" opacity={1 - smooth(0.8, 1.5, kb)}
				strokeDasharray={kb > 0 ? undefined : `${circ * draw} ${circ}`}>
				{kb > 0 ? arcs : <circle cx={540} cy={960} r={R} transform="rotate(-90 540 960)" />}
			</g>
		</svg>
	);
};

export const Typo: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = frame / fps;
	return (
		<>
			<PerfectCircle t={t} />
			{LINES.map((l) => <LineView key={l.id} l={l} t={t} />)}
		</>
	);
};
