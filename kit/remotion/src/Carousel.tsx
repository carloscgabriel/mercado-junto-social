import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';
import {Phone} from './Screenshot';

// Carrossel do Instagram e do LinkedIn: 5 imagens de 1080 x 1350 (4:5).
// Telas reais do app (public/caps), sem e-mails pessoais.

export type SlideProps = {n: number; caption: string; sub: string; images: string[]; last?: boolean; first?: boolean; total?: number};
const IOS = 2556 / 1180;
const AND = 2340 / 1080;
const isAndroid = (s: string) => s.startsWith('clean_A_');

// n = 0 esconde o contador (post de imagem única); total = número de imagens do carrossel.
const Header: React.FC<{n: number; total?: number}> = ({n, total}) => (
  <div style={{position: 'absolute', left: 64, right: 64, top: 56, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
      <Img src={staticFile('img/app_icon.png')} style={{width: 56, height: 56, borderRadius: 13}} />
      <Wordmark size={38} style={{letterSpacing: 0}} />
    </div>
    <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 28, color: C.cream, opacity: 0.7}}>{n ? `${n}/${total ?? 5}` : ''}</div>
  </div>
);

export const Slide: React.FC<SlideProps> = ({n, caption, sub, images, last, first, total}) => {
  useBrandFonts();
  const two = images.length === 2;
  const ph = (src: string, width: number, style: React.CSSProperties) => (
    <Phone src={src} width={width} aspect={isAndroid(src) ? AND : IOS} radius={isAndroid(src) ? 0.06 : 0.105} style={style} />
  );
  return (
    <AbsoluteFill>
      <Background>
        <Header n={n} total={total} />
        <div style={{position: 'absolute', left: 80, right: 80, top: last ? 330 : 175, textAlign: 'center',
          display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          {last ? (
            <Img src={staticFile('img/app_icon.png')} style={{width: 170, height: 170, borderRadius: 38, marginBottom: 40,
              boxShadow: '0 14px 40px rgba(0,0,0,0.35)'}} />
          ) : (
            <div style={{width: 80, height: 8, borderRadius: 4, background: C.sun, marginBottom: 30}} />
          )}
          <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: first ? 92 : 76, lineHeight: 1.07, color: C.cream,
            letterSpacing: -1, whiteSpace: 'pre-line'}}>{serifText(caption, first ? 92 : 76)}</div>
          <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 36, lineHeight: 1.35, color: C.cream, opacity: 0.88,
            marginTop: 24, maxWidth: 880, textWrap: 'balance'} as React.CSSProperties}>{sub}</div>
          {last ? (
            <>
              <div style={{display: 'flex', gap: 24, marginTop: 56, alignItems: 'center'}}>
                <Img src={staticFile('img/badge-app-store.svg')} style={{height: 92}} />
                <Img src={staticFile('img/badge-google-play.png')} style={{height: 92}} />
              </div>
              <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 54, color: C.sun, marginTop: 56}}>mercadojunto.com.br</div>
            </>
          ) : null}
        </div>
        {last ? null : two ? (
          <>
            {ph(images[0], 430, {left: 85, top: first ? 720 : 640, transform: 'rotate(-5deg)'})}
            {ph(images[1], 430, {left: 545, top: first ? 760 : 680, transform: 'rotate(5deg)'})}
          </>
        ) : (
          ph(images[0], 520, {left: (1080 - 520 - 2 * Math.round(520 * 0.024)) / 2, top: 600})
        )}
        {first ? (
          <div style={{position: 'absolute', right: 0, bottom: 70, background: C.sun, color: C.pine, fontFamily: SANS,
            fontWeight: 700, fontSize: 32, padding: '16px 34px 16px 30px', borderRadius: '40px 0 0 40px',
            boxShadow: '0 10px 30px rgba(0,0,0,0.35)'}}>Arraste para o lado →</div>
        ) : null}
      </Background>
    </AbsoluteFill>
  );
};

export const SLIDES: SlideProps[] = [
  {n: 1, first: true, caption: 'Cadê a lista\ndo mercado?',
    sub: 'No grupo da família, no papel da geladeira ou na cabeça de alguém?',
    images: ['clean_IMG_0388.png', 'clean_A_lista_topo.png']},
  {n: 2, caption: 'Uma lista só,\nno celular de todos',
    sub: 'O que um põe na lista aparece na hora para os outros, no iPhone e no Android.',
    images: ['clean_FRAME_lista.png', 'clean_A_lista_meio.png']},
  {n: 3, caption: 'Pegou no mercado?\nSome da lista de todos',
    sub: 'Ninguém compra em dobro. Tirou sem querer? É só desfazer.',
    images: ['clean_IMG_0391.png']},
  {n: 4, caption: 'Chame quem compra\ncom você por um link',
    sub: 'Pelo WhatsApp: a pessoa toca no link, pede para entrar e você aprova.',
    images: ['clean_IMG_0392.png', 'clean_A_pedido.png']},
  {n: 5, last: true, caption: 'Grátis e\nsem anúncios',
    sub: 'Até 10 pessoas na mesma lista. Sem assinatura e sem venda de dados.',
    images: []},
];
