import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';

// Capas dos perfis: Página do Facebook (1640 x 624) e banner do canal do YouTube (2560 x 1440).
// O que importa fica na área visível em todos os aparelhos: no Facebook, o centro (o celular corta
// as laterais e a foto do perfil cobre o canto inferior esquerdo no computador); no YouTube, o
// retângulo central de 1546 x 423. Nas laterais, itens de lista com a quantidade, como no app.

const CHIPS: [string, string][] = [
  ['Leite', 'x3'], ['Pão francês', 'x6'], ['Café', ''], ['Banana', 'x6'], ['Arroz', '5kg'],
  ['Detergente', 'x2'], ['Ovos', 'x12'], ['Tomate', ''], ['Queijo', '500g'], ['Farofa', ''],
];

const Chip: React.FC<{text: string; qty: string; scale: number; style: React.CSSProperties}> = ({text, qty, scale, style}) => (
  <div style={{position: 'absolute', display: 'flex', alignItems: 'center', gap: 16 * scale, padding: `${14 * scale}px ${26 * scale}px`,
    borderRadius: 18 * scale, background: C.paper, boxShadow: '0 10px 30px rgba(0,0,0,0.25)', ...style}}>
    <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30 * scale, color: C.ink, whiteSpace: 'nowrap'}}>{text}</div>
    {qty ? (
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 24 * scale, color: C.forest, background: C.cream,
        borderRadius: 10 * scale, padding: `${3 * scale}px ${10 * scale}px`}}>{qty}</div>
    ) : null}
  </div>
);

const Lockup: React.FC<{scale: number}> = ({scale}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center'}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 26 * scale}}>
      <Img src={staticFile('img/app_icon.png')} style={{width: 120 * scale, height: 120 * scale, borderRadius: 27 * scale,
        boxShadow: '0 12px 34px rgba(0,0,0,0.35)'}} />
      <Wordmark size={104 * scale} style={{letterSpacing: 0}} />
    </div>
    <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 50 * scale, color: C.cream, marginTop: 22 * scale, letterSpacing: -0.5}}>
      {serifText('A lista de compras da casa, no celular de todo mundo', 50 * scale)}
    </div>
    <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 34 * scale, color: C.sun, marginTop: 16 * scale}}>
      Grátis e sem anúncios · iPhone e Android
    </div>
  </div>
);

// Posições das listas laterais, em frações da largura e da altura úteis
const side = (w: number, h: number, scale: number, left: boolean) =>
  CHIPS.slice(left ? 0 : 5, left ? 5 : 10).map(([t, q], i) => {
    const row = i * (h / 5.2) + h * 0.06;
    const x = (left ? 0.035 : 0.83) * w + ((i % 2) * 0.035 * w) * (left ? 1 : -1);
    return <Chip key={t} text={t} qty={q} scale={scale} style={{left: x, top: row, opacity: i % 2 ? 0.92 : 0.8,
      transform: `rotate(${(i % 2 ? 2 : -2)}deg)`}} />;
  });

export const CapaFacebook: React.FC = () => {
  useBrandFonts();
  return (
    <AbsoluteFill>
      <Background>
        {side(1640, 624, 0.85, true)}
        {side(1640, 624, 0.85, false)}
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 10}}>
          <Lockup scale={0.82} />
        </AbsoluteFill>
      </Background>
    </AbsoluteFill>
  );
};

export const BannerYouTube: React.FC = () => {
  useBrandFonts();
  // faixa visível no computador: 2560 x 423, centrada na altura
  const top = (1440 - 423) / 2;
  return (
    <AbsoluteFill>
      <Background>
        <div style={{position: 'absolute', left: 0, right: 0, top, height: 423}}>
          {side(2560, 423, 0.8, true)}
          {side(2560, 423, 0.8, false)}
          <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
            <Lockup scale={0.95} />
          </AbsoluteFill>
        </div>
      </Background>
    </AbsoluteFill>
  );
};
