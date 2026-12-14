import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, SANS, SERIF, serifText, useBrandFonts} from './brand';
import {Phone} from './Screenshot';

// Cartaz A4 (prédio, padaria, mercado do bairro): 2480 x 3508 (300 dpi), fundo claro
// para gastar pouca tinta. QR code de mercadojunto.com.br/qr (conta como "cartaz" no GoatCounter).

const k = 2480 / 1240; // desenho na base de 1240 px de largura (A4 a 150 dpi)

const Bullet: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{display: 'flex', alignItems: 'flex-start', gap: 22, marginTop: 26}}>
    <div style={{flex: 'none', width: 44, height: 44, borderRadius: 22, background: C.forest, color: C.cream,
      fontFamily: SANS, fontWeight: 700, fontSize: 28, display: 'flex', alignItems: 'center', justifyContent: 'center', marginTop: 4}}>✓</div>
    <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 38, lineHeight: 1.28, color: C.ink}}>{children}</div>
  </div>
);

export const Poster: React.FC = () => {
  useBrandFonts();
  return (
    <AbsoluteFill style={{background: C.paper}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1240, height: 1754, transform: `scale(${k})`, transformOrigin: '0 0'}}>
        {/* faixa superior */}
        <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 210, background: C.deep,
          display: 'flex', alignItems: 'center', gap: 26, paddingLeft: 90}}>
          <Img src={staticFile('img/app_icon.png')} style={{width: 120, height: 120, borderRadius: 28}} />
          <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 82, color: C.cream, letterSpacing: -0.5}}>
            {serifText('MercadoJunto', 82)}
          </div>
        </div>
        {/* título */}
        <div style={{position: 'absolute', left: 90, right: 90, top: 290}}>
          <div style={{width: 90, height: 10, borderRadius: 5, background: C.sun, marginBottom: 34}} />
          <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 98, lineHeight: 1.04, color: C.deep, letterSpacing: -1.5, whiteSpace: 'pre-line'}}>
            {serifText('A lista de compras\nda casa, no celular\nde todo mundo', 98)}
          </div>
        </div>
        {/* itens e celulares */}
        <div style={{position: 'absolute', left: 90, width: 610, top: 700}}>
          <Bullet>O que um põe na lista aparece na hora para os outros</Bullet>
          <Bullet>Pegou no mercado? Some da lista de todos</Bullet>
          <Bullet>Até 10 pessoas, no iPhone e no Android</Bullet>
        </div>
        <Phone src="clean_IMG_0388.png" width={330} style={{left: 790, top: 640, transform: 'rotate(4deg)'}} />
        {/* QR code */}
        <div style={{position: 'absolute', left: 60, right: 60, bottom: 60, height: 520, borderRadius: 40, background: C.deep,
          display: 'flex', alignItems: 'center', padding: '0 60px', gap: 60, boxSizing: 'border-box'}}>
          <div style={{flex: 'none', background: '#fff', padding: 26, borderRadius: 26}}>
            <Img src={staticFile('img/qr-cartaz.png')} style={{width: 380, height: 380, display: 'block'}} />
          </div>
          <div>
            <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 64, lineHeight: 1.05, color: C.cream, whiteSpace: 'pre-line'}}>
              {serifText('Grátis e\nsem anúncios', 64)}
            </div>
            <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 34, lineHeight: 1.3, color: C.cream, opacity: 0.9, marginTop: 20}}>
              Aponte a câmera do celular para o código e baixe o app
            </div>
            <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 40, color: C.sun, marginTop: 22}}>mercadojunto.com.br</div>
            <div style={{display: 'flex', gap: 16, marginTop: 26}}>
              <Img src={staticFile('img/badge-app-store.svg')} style={{height: 62}} />
              <Img src={staticFile('img/badge-google-play.png')} style={{height: 62}} />
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
