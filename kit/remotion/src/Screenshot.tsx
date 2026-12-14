import React from 'react';
import {AbsoluteFill, Img, staticFile, useVideoConfig} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts} from './brand';

// Capturas da App Store. Desenho na base de 1179 px de largura (iPhone com
// Dynamic Island, tela média — 1179 x 2556) e escalado para as outras medidas.

export type ShotProps = {
  caption: string;
  sub: string;
  images: string[]; // 1 ou 2 capturas limpas (public/caps)
  icon?: boolean;
};

const BASE_W = 1179;

export const Phone: React.FC<{src: string; width: number; style?: React.CSSProperties; aspect?: number; radius?: number}> = ({src, width, style, aspect, radius}) => {
  const bezel = Math.round(width * 0.024);
  const r = Math.round(width * (radius ?? 0.105));
  const h = Math.round(width * (aspect ?? 2556 / 1180));
  return (
    <div style={{position: 'absolute', padding: bezel, borderRadius: r + bezel, background: '#0b1610',
      boxShadow: '0 50px 120px rgba(0,0,0,0.5), inset 0 0 0 3px rgba(255,255,255,0.08)', ...style}}>
      <div style={{width, height: h, borderRadius: r, overflow: 'hidden', background: '#fff'}}>
        <Img src={staticFile('caps/' + src)} style={{width, height: h, display: 'block'}} />
      </div>
    </div>
  );
};

export const Screenshot: React.FC<ShotProps> = ({caption, sub, images, icon}) => {
  useBrandFonts();
  const {width, height} = useVideoConfig();
  const k = width / BASE_W;
  const baseH = height / k;
  const two = images.length === 2;
  return (
    <AbsoluteFill>
      <Background>
        <div style={{position: 'absolute', left: 0, top: 0, width: BASE_W, height: baseH,
          transform: `scale(${k})`, transformOrigin: '0 0'}}>
          <div style={{position: 'absolute', left: 90, right: 90, top: icon ? 120 : 170, textAlign: 'center',
            display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            {icon ? (
              <Img src={staticFile('img/app_icon.png')} style={{width: 150, height: 150, borderRadius: 34,
                marginBottom: 34, boxShadow: '0 14px 40px rgba(0,0,0,0.35)'}} />
            ) : (
              <div style={{width: 90, height: 9, borderRadius: 5, background: C.sun, marginBottom: 40}} />
            )}
            <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 84, lineHeight: 1.08, color: C.cream,
              letterSpacing: -1, whiteSpace: 'pre-line', textWrap: 'balance'} as React.CSSProperties}>{serifText(caption, 84)}</div>
            <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 44, lineHeight: 1.3, color: C.cream,
              opacity: 0.85, marginTop: 30, textWrap: 'balance'} as React.CSSProperties}>{sub}</div>
          </div>
          {two ? (
            <>
              <Phone src={images[0]} width={620} style={{left: 30, top: 820, transform: 'rotate(-6deg)'}} />
              <Phone src={images[1]} width={620} style={{left: 500, top: 900, transform: 'rotate(6deg)'}} />
            </>
          ) : (
            <Phone src={images[0]} width={880} style={{left: (BASE_W - 880 - 2 * Math.round(880 * 0.024)) / 2, top: 700}} />
          )}
        </div>
      </Background>
    </AbsoluteFill>
  );
};

export const SHOTS: ShotProps[] = [
  {caption: 'Uma lista para\naté 10 pessoas', sub: 'O que um adiciona aparece na hora para todos', images: ['clean_IMG_0388.png']},
  {caption: 'Pegou no mercado?\nSome da lista de todos', sub: 'E, se errar, é só desfazer', images: ['clean_IMG_0391.png']},
  {caption: 'Chame quem compra\ncom você por um link', sub: 'A pessoa toca no link e pede para entrar', images: ['clean_IMG_0392.png']},
  {caption: 'Busque o produto\nou tire uma foto', sub: 'Milhares de produtos com foto, ou cadastre o seu', images: ['clean_IMG_0389.png', 'clean_IMG_0390.png']},
  {caption: 'Você decide quem\npode editar', sub: 'Permissões para adicionar, alterar e remover', images: ['clean_IMG_0400.png']},
  {caption: 'Grátis e sem anúncios', sub: 'Sem assinatura. Seus dados não são vendidos.', images: ['clean_FRAME_lista.png'], icon: true},
];
