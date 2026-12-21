import {loadFont} from '@remotion/fonts';
import anton from '@fontsource/anton/files/anton-latin-400-normal.woff2';
import pfi600 from '@fontsource/playfair-display/files/playfair-display-latin-600-italic.woff2';
import pfi800 from '@fontsource/playfair-display/files/playfair-display-latin-800-italic.woff2';

loadFont({family: 'Anton', url: anton, weight: '400'});
loadFont({family: 'Playfair Display', url: pfi600, weight: '600', style: 'italic'});
loadFont({family: 'Playfair Display', url: pfi800, weight: '800', style: 'italic'});
