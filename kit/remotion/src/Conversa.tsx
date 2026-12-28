import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Background, C, SANS, useBrandFonts} from './brand';
import gen from './conversa.gen.json';

// Conversa simulada (Reels, TikTok): 1080 x 1920, 30 fps. Tela de conversa nossa, sem imitar aplicativo real.
// O roteiro (kit/roteiros/, tipo "conversa") vai inteiro para src/conversa.gen.json por tools/montar_conversa.py,
// que também gera a trilha dos avisos. Loop: os últimos itens repetem os primeiros e enchem a área, então o
// último quadro é igual ao primeiro (o montar_conversa.py confere).

type Item = {t: number; tipo: 'aviso' | 'msg' | 'visto'; quem?: string; texto: string; folga?: number};
type Pessoa = {nome: string; cor: string; foto: string; dono?: boolean};
export type ConversaVideo = {
  fim: number; titulo: string[]; grupo: string; data: string; fixada?: string; pessoas: Record<string, Pessoa>;
  itens: Item[];                                   // t em segundos; negativo = já está na tela no primeiro quadro
  digitando: {de: number; ate: number; texto: string}[];
  audio?: string;
};
export const CONVERSAS = gen as unknown as Record<string, ConversaVideo>;
export const conversaFrames = (v: ConversaVideo) => Math.round(v.fim * 30);

const ALTURA = 850;                                // área das mensagens
const LETRA = 74;

const useBaloo = () => {
  const [h] = useState(() => delayRender('baloo'));
  useEffect(() => {
    new FontFace('Baloo', `url(${staticFile('fonts/baloo.ttf')})`, {weight: '400 800'}).load().then((f) => {
      (document.fonts as any).add(f); continueRender(h);
    });
  }, [h]);
};

// Abre espaço de 0 à altura inteira do item, empurrando os de cima.
const Abre: React.FC<{p: number; children: React.ReactNode}> = ({p, children}) => (
  <div style={{display: 'grid', gridTemplateRows: `${p}fr`, flexShrink: 0}}>
    <div style={{overflow: p < 1 ? 'hidden' : 'visible', minHeight: 0}}>{children}</div>
  </div>
);

const Pontos: React.FC<{f: number}> = ({f}) => (
  <span style={{display: 'inline-flex', gap: 9, marginRight: 18}}>
    {[0, 1, 2].map((i) => (
      <span key={i} style={{width: 15, height: 15, borderRadius: 9, background: C.forest, opacity: 0.35 + 0.65 * Math.max(0, Math.sin((f - i * 4) * 0.42)),
        transform: `translateY(${-6 * Math.max(0, Math.sin((f - i * 4) * 0.42))}px)`}} />
    ))}
  </span>
);

export const Conversa: React.FC<{id: string}> = ({id}) => {
  useBrandFonts(); useBaloo();
  const v = CONVERSAS[id]; const f = useCurrentFrame();
  const entra = (t: number, dur = 6) => (t < 0 ? 1 : interpolate(f, [t * 30, t * 30 + dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
  const dig = v.digitando.find((d) => f >= d.de * 30 && f < d.ate * 30);
  return (
    <AbsoluteFill>
      <Background />
      {/* título fixo, igual do primeiro ao último quadro */}
      <div style={{position: 'absolute', top: 176, left: 40, width: 1000, background: '#faf5e8', borderRadius: 22, overflow: 'hidden', boxShadow: '10px 12px 0 rgba(8,20,14,.38)'}}>
        <div style={{height: 26, background: '#cd3a32'}} />
        <div style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 92, lineHeight: 1.0, color: '#26242e', textAlign: 'center', padding: '22px 0 12px', letterSpacing: -0.5}}>
          {v.titulo.map((l, i) => <div key={i} style={{whiteSpace: 'nowrap'}}>{l}</div>)}
        </div>
      </div>
      {/* a conversa */}
      <div style={{position: 'absolute', top: 446, left: 40, width: 1000, borderRadius: 34, overflow: 'hidden', background: '#efe6d6', boxShadow: '0 18px 50px rgba(0,0,0,.40)'}}>
        <div style={{height: 122, background: '#26364a', display: 'flex', alignItems: 'center', padding: '0 34px', position: 'relative', zIndex: 3}}>
          <div style={{display: 'flex'}}>
            {Object.values(v.pessoas).map((p, i) => (
              <Img key={i} src={staticFile(p.foto)} style={{width: 78, height: 78, borderRadius: 40, border: '4px solid #26364a', marginLeft: i ? -26 : 0}} />
            ))}
          </div>
          <div style={{marginLeft: 22, fontFamily: SANS, color: '#fff'}}>
            <div style={{fontWeight: 700, fontSize: 42, lineHeight: 1.1}}>{v.grupo}</div>
            <div style={{fontWeight: 500, fontSize: 30, color: '#b9c6d6', lineHeight: 1.25}}>{Object.values(v.pessoas).map((p) => p.nome).join(', ')}</div>
          </div>
        </div>
        {v.fixada ? (
          <div style={{height: 78, background: '#fbf7ef', display: 'flex', alignItems: 'center', padding: '0 34px', position: 'relative', zIndex: 3, borderBottom: '3px solid #dccfb8',
            fontFamily: SANS, fontWeight: 600, fontSize: 34, color: '#5a5240'}}>
            <svg width="34" height="40" viewBox="0 0 34 40" style={{marginRight: 16}}><path d="M10 3 h14 l-2 13 l7 7 H5 l7 -7 z M17 23 v14" fill="#cd3a32" stroke="#cd3a32" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" /></svg>{v.fixada}
          </div>
        ) : null}
        <div style={{height: ALTURA, position: 'relative', overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, padding: '0 34px 26px', display: 'flex', flexDirection: 'column'}}>
            {v.itens.map((it, i) => {
              if (it.t * 30 > f) return null;
              const p = entra(it.t); const q = it.quem ? v.pessoas[it.quem] : undefined;
              if (it.tipo === 'aviso') {
                return (
                  <Abre key={i} p={p}><div style={{paddingTop: 16 + (it.folga ?? 0), textAlign: 'center'}}>
                    <span style={{display: 'inline-block', background: '#d8ccb6', color: '#4a4335', fontFamily: SANS, fontWeight: 600, fontSize: 45, padding: '9px 32px', borderRadius: 30, opacity: p}}>{it.texto}</span>
                  </div></Abre>
                );
              }
              if (it.tipo === 'visto') {
                // no primeiro quadro, o "Visto" pulsa junto com o som dele
                const pulso = it.t < 0 ? 1 + 0.10 * Math.sin(Math.PI * Math.min(1, f / 9)) : 1;
                return (
                  <Abre key={i} p={p}><div style={{padding: '12px 76px 0 0', textAlign: 'right', fontFamily: SANS, fontWeight: 700, fontSize: 45, color: '#2f6fa8', opacity: p}}>
                    <span style={{display: 'inline-block', transform: `scale(${pulso})`, transformOrigin: '100% 50%'}}>
                      <svg width="56" height="36" viewBox="0 0 56 36" style={{marginRight: 14, verticalAlign: -4}}>
                        <path d="M3 18 Q28 -10 53 18 Q28 46 3 18 z" fill="none" stroke="#2f6fa8" strokeWidth="5" strokeLinejoin="round" /><circle cx="28" cy="18" r="7.5" fill="#2f6fa8" /></svg>{it.texto}
                    </span>
                  </div></Abre>
                );
              }
              const s = 0.86 + 0.14 * p; const d = q!.dono;
              return (
                <Abre key={i} p={p}><div style={{paddingTop: 18, display: 'flex', justifyContent: d ? 'flex-end' : 'flex-start', paddingRight: d ? 70 : 0, opacity: Math.min(1, p * 1.6),
                  transform: `scale(${s})`, transformOrigin: d ? '100% 100%' : '0% 100%'}}>
                  <Img src={staticFile(q!.foto)} style={{width: 100, height: 100, borderRadius: 60, marginRight: 16, flexShrink: 0}} />
                  <div style={{background: q!.cor, borderRadius: '10px 34px 34px 34px', padding: '14px 32px 20px', maxWidth: 760, boxShadow: '0 3px 0 rgba(60,45,20,.16)'}}>
                    <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 34, color: 'rgba(30,34,48,.62)', lineHeight: 1.15}}>{q!.nome}</div>
                    <div style={{fontFamily: SANS, fontWeight: 600, fontSize: LETRA, color: '#1b1f2a', lineHeight: 1.13, letterSpacing: -1, whiteSpace: 'pre-line'} as React.CSSProperties}>{it.texto}</div>
                  </div>
                </div></Abre>
              );
            })}
            {dig ? (
              <div style={{paddingTop: 18, fontFamily: SANS, fontWeight: 600, fontSize: 47, color: C.forest, display: 'flex', alignItems: 'center'}}><Pontos f={f} />{dig.texto}</div>
            ) : null}
          </div>
          <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 84, background: 'linear-gradient(#efe6d6 72%, rgba(239,230,214,0))', textAlign: 'center', paddingTop: 16}}>
            <span style={{fontFamily: SANS, fontWeight: 700, fontSize: 32, color: '#7a6f58', letterSpacing: 1}}>{v.data}</span>
          </div>
        </div>
      </div>
      {v.audio ? <Audio src={staticFile(v.audio)} /> : null}
    </AbsoluteFill>
  );
};
