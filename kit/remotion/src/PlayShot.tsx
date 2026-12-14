import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';
import {Phone} from './Screenshot';

// Capturas da Google Play: 1080 x 1920 (9:16), telas do Android.
export type PlayProps = {caption: string; sub: string; images: string[]; icon?: boolean; top?: number};
const ASPECT = 2340 / 1080;

export const PlayShot: React.FC<PlayProps> = ({caption, sub, images, icon, top}) => {
  useBrandFonts();
  const two = images.length === 2;
  return (
    <AbsoluteFill>
      <Background>
        <div style={{position: 'absolute', left: 80, right: 80, top: icon ? 80 : 120, textAlign: 'center',
          display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          {icon ? (
            <Img src={staticFile('img/app_icon.png')} style={{width: 130, height: 130, borderRadius: 30,
              marginBottom: 28, boxShadow: '0 14px 40px rgba(0,0,0,0.35)'}} />
          ) : (
            <div style={{width: 80, height: 8, borderRadius: 4, background: C.sun, marginBottom: 34}} />
          )}
          <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 78, lineHeight: 1.08, color: C.cream,
            letterSpacing: -1, whiteSpace: 'pre-line', textWrap: 'balance'} as React.CSSProperties}>{serifText(caption, 78)}</div>
          <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 40, lineHeight: 1.3, color: C.cream,
            opacity: 0.85, marginTop: 24, textWrap: 'balance'} as React.CSSProperties}>{sub}</div>
        </div>
        {two ? (
          <>
            <Phone src={images[0]} width={540} aspect={ASPECT} radius={0.06} style={{left: 30, top: 700, transform: 'rotate(-6deg)'}} />
            <Phone src={images[1]} width={540} aspect={ASPECT} radius={0.06} style={{left: 490, top: 770, transform: 'rotate(6deg)'}} />
          </>
        ) : (
          <Phone src={images[0]} width={720} aspect={ASPECT} radius={0.06} style={{left: (1080 - 720 - 2 * Math.round(720 * 0.024)) / 2, top: top ?? 590}} />
        )}
      </Background>
    </AbsoluteFill>
  );
};

export const PLAY_SHOTS: PlayProps[] = [
  {caption: 'Uma lista para\naté 10 pessoas', sub: 'O que um adiciona aparece na hora para todos', images: ['clean_A_lista_meio.png']},
  {caption: 'Pegou no mercado?\nSome da lista de todos', sub: 'E, se errar, é só desfazer', images: ['clean_A_desfazer.png'], top: 530},
  {caption: 'Chame quem compra\ncom você por um link', sub: 'A pessoa toca no link, pede para entrar e você aprova', images: ['clean_A_pedido.png']},
  {caption: 'Busque o produto\nou tire uma foto', sub: 'Milhares de produtos com foto, ou cadastre o seu', images: ['clean_A_resultados.png', 'clean_A_foto.png']},
  {caption: 'Você decide quem\npode editar', sub: 'Permissões para adicionar, alterar e remover', images: ['clean_A_permissoes.png']},
  {caption: 'Grátis e sem anúncios', sub: 'No Android e no iPhone. Seus dados não são vendidos.', images: ['clean_A_lista_topo.png'], icon: true},
];

export const FeatureGraphic: React.FC = () => {
  useBrandFonts();
  return (
    <AbsoluteFill>
      <Background>
        <div style={{position: 'absolute', left: 64, top: 0, bottom: 0, width: 560, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <Img src={staticFile('img/app_icon.png')} style={{width: 96, height: 96, borderRadius: 22, boxShadow: '0 10px 30px rgba(0,0,0,0.35)'}} />
            <Wordmark size={60} />
          </div>
          <div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 40, lineHeight: 1.15, color: C.cream, marginTop: 30}}>A lista de compras da casa toda, em tempo real</div>
          <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 26, color: C.sun, marginTop: 18}}>Grátis e sem anúncios</div>
        </div>
        <Phone src="clean_A_lista_topo.png" width={300} aspect={ASPECT} radius={0.06} style={{left: 680, top: 60, transform: 'rotate(-4deg)'}} />
      </Background>
    </AbsoluteFill>
  );
};
