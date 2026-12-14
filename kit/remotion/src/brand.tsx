import React, {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

export const C = {
  forest: '#2f6b3d',
  deep: '#1f4a2a',
  pine: '#13351f',
  cream: '#f4ecdc',
  paper: '#fbf7ef',
  sun: '#f0b94a',
  ink: '#1a2a23',
};

export const SERIF = 'Fraunces';
export const SANS = 'Inter';

const FONTS: [string, string, string][] = [
  [SERIF, 'fraunces-latin-800-normal.woff2', '800'],
  [SERIF, 'fraunces-latin-700-normal.woff2', '700'],
  [SANS, 'inter-latin-500-normal.woff2', '500'],
  [SANS, 'inter-latin-600-normal.woff2', '600'],
  [SANS, 'inter-latin-700-normal.woff2', '700'],
  ['Gelasio', 'gelasio-wght.ttf', '400 700'],
];

// Carrega as fontes da marca (as mesmas do site) antes do primeiro quadro.
export const useBrandFonts = () => {
  const [handle] = useState(() => delayRender('fontes'));
  useEffect(() => {
    Promise.all(
      FONTS.map(([family, file, weight]) => {
        const f = new FontFace(family, `url(${staticFile('fonts/' + file)})`, {weight});
        return f.load().then((l) => {
          (document.fonts as any).add(l);
        });
      })
    ).then(() => continueRender(handle));
  }, [handle]);
};

// Nome do app. O J da Fraunces desce abaixo da linha e parece torto; usa o J do Gelasio
// (mesmo desenho do Georgia, como o "j" do site), com um traço leve para igualar o peso.
export const Wordmark: React.FC<{size: number; style?: React.CSSProperties}> = ({size, style}) => (
  <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: size, color: C.cream, letterSpacing: -0.5, ...style}}>
    Mercado
    <span style={{fontFamily: 'Gelasio', fontWeight: 700, WebkitTextStroke: `${(size * 0.012).toFixed(2)}px ${C.cream}`,
      marginLeft: size * 0.01}}>J</span>
    unto
  </div>
);

// Títulos em Fraunces: o J/j desce abaixo da linha e a haste do f entorta embaixo, e as duas
// letras parecem tortas. Essas letras vêm do Gelasio (como no site), com um traço leve para
// igualar o peso 800 da Fraunces.
export const serifText = (text: string, size: number): React.ReactNode =>
  text.split(/([fjJ])/).map((part, i) =>
    /^[fjJ]$/.test(part) ? (
      <span key={i} style={{fontFamily: 'Gelasio', fontWeight: 700,
        WebkitTextStroke: `${(size * 0.012).toFixed(2)}px currentColor`}}>{part}</span>
    ) : (
      part
    )
  );

export const Background: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      background: `radial-gradient(120% 70% at 50% 0%, ${C.forest} 0%, ${C.deep} 55%, ${C.pine} 100%)`,
      overflow: 'hidden',
    }}
  >
    {children}
  </div>
);
