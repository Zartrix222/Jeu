import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import {TL} from './data';

export const RemotionRoot: React.FC = () => (
	<>
		<Composition id="Main" component={Main} durationInFrames={Math.ceil(TL.total * 60)} fps={60} width={1080} height={1920} defaultProps={{withAudio: false}} />
	</>
);
