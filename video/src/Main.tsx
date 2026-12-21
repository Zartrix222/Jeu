import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ACT, IMPACTS, clamp, impactEnv, lerp, noise1, smooth} from './data';
import {Space} from './Space';
import {Typo} from './Typo';
import './fonts';

export const Main: React.FC<{withAudio?: boolean}> = ({withAudio}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = frame / fps;
	const imp = impactEnv(t, 0.22);
	const shakeX = noise1(t * 24, 11) * imp * 22;
	const shakeY = noise1(t * 24, 12) * imp * 22;
	const shakeR = noise1(t * 18, 13) * imp * 1.2;
	// flashs blancs sur les impacts
	let flash = 0;
	for (const [ti, f] of IMPACTS) if (t >= ti) flash += Math.exp(-(t - ti) / 0.07) * 0.45 * f;
	const bigFlash = t >= ACT.go ? Math.exp(-(t - ACT.go) / 0.5) * 0.95 : 0;
	flash = clamp(flash);
	// respiration lente de caméra
	const breathe = 1 + 0.012 * Math.sin(t * 0.6);
	const zoom = breathe + imp * 0.05;
	// fondu d'entrée / de sortie
	const fadeIn = smooth(0.0, 0.18, t);
	const fadeOut = 1 - smooth(ACT.end - 1.4, ACT.end - 0.05, t);
	const vign = lerp(0.75, 0.35, smooth(ACT.climax, ACT.go, t));
	return (
		<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
			<AbsoluteFill style={{opacity: fadeIn * fadeOut}}>
				<AbsoluteFill style={{transform: `translate(${shakeX * 0.5}px, ${shakeY * 0.5}px) scale(${zoom})`}}>
					<Space />
				</AbsoluteFill>
				<AbsoluteFill style={{background: '#fff4dc', opacity: bigFlash}} />
				<AbsoluteFill style={{perspective: 1300, perspectiveOrigin: '50% 50%'}}>
					<AbsoluteFill style={{transformStyle: 'preserve-3d', transform: `translate(${shakeX}px, ${shakeY}px) rotate(${shakeR}deg) scale(${zoom})`}}>
						<Typo />
					</AbsoluteFill>
				</AbsoluteFill>
				<AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 45%, rgba(0,0,0,${vign}) 100%)`}} />
				<AbsoluteFill style={{background: '#fff8ec', opacity: flash, mixBlendMode: 'screen'}} />
			</AbsoluteFill>
			{withAudio && <Audio src={staticFile('mix.wav')} />}
		</AbsoluteFill>
	);
};
