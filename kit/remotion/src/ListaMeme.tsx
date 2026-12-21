import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';
import {Phone} from './Screenshot';

// Carrossel de humor em listas: cada imagem é uma "lista de compras" escrita por alguém
// (bloco de papel com itens), e a última mostra o MercadoJunto com uma tela real do app.
// 1080 x 1350 (4:5), para Instagram, Facebook e modo foto do TikTok.
// Dados em src/listas.gen.json: {"<id>": {"slides": [ ... ]}}, copiados do roteiro (kit/roteiros/, tipo
// "carrossel-listas"); no repositório o arquivo fica vazio.

export type ListaSlide = {
  tipo: 'capa' | 'lista' | 'final';
  titulo: string;          // capa e final: título grande; lista: de quem é a lista
  sub?: string;            // texto menor abaixo do título
  itens?: string[];        // lista: os itens (um "~" no início risca o item)
  nota?: string;           // lista: comentário escrito à mão no pé do papel
  imagem?: string;         // final: captura real em public/caps
  n?: number;
  total?: number;
};

const Header: React.FC<{n?: number; total?: number}> = ({n, total}) => (
  <div style={{position: 'absolute', left: 64, right: 64, top: 52, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
      <Img src={staticFile('img/app_icon.png')} style={{width: 50, height: 50, borderRadius: 12}} />
      <Wordmark size={34} style={{letterSpacing: 0}} />
    </div>
    <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 28, color: C.cream, opacity: 0.7}}>{n ? `${n}/${total}` : ''}</div>
  </div>
);

const Papel: React.FC<{s: ListaSlide}> = ({s}) => {
  const itens = s.itens ?? [];
  const fs = itens.length > 6 ? 46 : 52;
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 150, bottom: 110, background: C.paper, borderRadius: 18,
      transform: 'rotate(-1.2deg)', boxShadow: '0 24px 60px rgba(0,0,0,0.4)', overflow: 'hidden'}}>
      {/* linhas do bloco */}
      <div style={{position: 'absolute', inset: 0, backgroundImage:
        'repeating-linear-gradient(to bottom, transparent 0, transparent 79px, rgba(47,107,61,0.18) 79px, rgba(47,107,61,0.18) 81px)',
        backgroundPosition: '0 268px'}} />
      <div style={{position: 'absolute', left: 120, top: 0, bottom: 0, width: 3, background: 'rgba(200,80,60,0.35)'}} />
      <div style={{position: 'absolute', left: 160, right: 60, top: 70}}>
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30, color: C.forest, letterSpacing: 2, textTransform: 'uppercase'}}>
          Lista da ceia</div>
        <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 70, lineHeight: 1.05, color: C.ink, marginTop: 10}}>
          {serifText(s.titulo, 70)}</div>
      </div>
      <div style={{position: 'absolute', left: 160, right: 60, top: 268}}>
        {itens.map((it, i) => {
          const riscado = it.startsWith('~');
          const txt = riscado ? it.slice(1) : it;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'flex-start', gap: 22, minHeight: 80, fontFamily: SANS, fontWeight: 500,
              fontSize: fs, lineHeight: '80px', color: C.ink}}>
              <div style={{flex: 'none', width: 34, height: 34, marginTop: 23, border: `4px solid ${C.forest}`, borderRadius: 8}} />
              <div style={{textDecoration: riscado ? 'line-through' : 'none', opacity: riscado ? 0.55 : 1,
                lineHeight: txt.length > 26 ? 1.25 : '80px', paddingTop: txt.length > 26 ? 12 : 0}}>{txt}</div>
            </div>
          );
        })}
      </div>
      {s.nota ? (
        <div style={{position: 'absolute', left: 160, right: 60, bottom: 60, fontFamily: SERIF, fontWeight: 700, fontStyle: 'italic',
          fontSize: 44, lineHeight: 1.2, color: '#b5462f', transform: 'rotate(-2deg)'}}>{serifText(s.nota, 44)}</div>
      ) : null}
    </div>
  );
};

export const ListaMemeSlide: React.FC<ListaSlide> = (s) => {
  useBrandFonts();
  if (s.tipo === 'lista') {
    return (
      <AbsoluteFill>
        <Background>
          <Header n={s.n} total={s.total} />
          <Papel s={s} />
        </Background>
      </AbsoluteFill>
    );
  }
  const capa = s.tipo === 'capa';
  return (
    <AbsoluteFill>
      <Background>
        <Header n={s.n} total={s.total} />
        <div style={{position: 'absolute', left: 80, right: 80, top: capa ? 200 : 175, textAlign: 'center',
          display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <div style={{width: 80, height: 8, borderRadius: 4, background: C.sun, marginBottom: 30}} />
          <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: capa ? 98 : 70, lineHeight: 1.06, color: C.cream,
            letterSpacing: -1, whiteSpace: 'pre-line'}}>{serifText(s.titulo, capa ? 98 : 70)}</div>
          {s.sub ? (
            <div style={{fontFamily: SANS, fontWeight: 500, fontSize: capa ? 42 : 34, lineHeight: 1.35, color: C.cream, opacity: 0.9,
              marginTop: 28, maxWidth: 880, whiteSpace: 'pre-line', textWrap: 'balance'} as React.CSSProperties}>{s.sub}</div>
          ) : null}
        </div>
        {s.imagem ? (
          <Phone src={s.imagem} width={360} aspect={2556 / 1180} radius={0.105}
            style={{left: (1080 - 360 - 2 * Math.round(360 * 0.024)) / 2, top: 640}} />
        ) : null}
        {s.tipo === 'final' ? (
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, display: 'flex', flexDirection: 'column', alignItems: 'center',
            background: 'linear-gradient(to bottom, rgba(19,53,31,0) 0%, rgba(19,53,31,1) 35%)', paddingTop: 110, paddingBottom: 50}}>
            <div style={{display: 'flex', gap: 22, alignItems: 'center'}}>
              <Img src={staticFile('img/badge-app-store.svg')} style={{height: 78}} />
              <Img src={staticFile('img/badge-google-play.png')} style={{height: 78}} />
            </div>
            <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 40, color: C.sun, marginTop: 22}}>Grátis e sem anúncios</div>
          </div>
        ) : null}
        {capa ? [-9, 5, -2].map((r, i) => (
          <div key={i} style={{position: 'absolute', left: 330 + (i - 1) * 60, top: 760 + i * 18, width: 420, height: 470,
            background: C.paper, borderRadius: 14, transform: `rotate(${r}deg)`, boxShadow: '0 20px 50px rgba(0,0,0,0.4)',
            backgroundImage: 'repeating-linear-gradient(to bottom, transparent 0, transparent 52px, rgba(47,107,61,0.18) 52px, rgba(47,107,61,0.18) 54px)',
            backgroundPosition: '0 120px', padding: '36px 0 0 70px', boxSizing: 'border-box'}}>
            {i === 2 ? (<>
              <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 22, color: C.forest, letterSpacing: 2}}>LISTA DA CEIA</div>
              <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 40, color: C.ink, marginTop: 6}}>Versão de quem?</div>
            </>) : null}
          </div>
        )) : null}
        {capa ? (
          <div style={{position: 'absolute', right: 0, bottom: 90, background: C.sun, color: C.pine, fontFamily: SANS,
            fontWeight: 700, fontSize: 34, padding: '18px 36px 18px 32px', borderRadius: '40px 0 0 40px',
            boxShadow: '0 10px 30px rgba(0,0,0,0.35)'}}>Arraste para o lado →</div>
        ) : null}
      </Background>
    </AbsoluteFill>
  );
};
