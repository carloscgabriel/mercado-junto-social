import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';
import {Phone} from './Screenshot';
import gen from './dica.gen.json';

// Vídeo de dica (Reels, TikTok, Shorts): 1080 x 1920, 30 fps. Texto grande na identidade do app,
// uma frase narrada por seção, com captura real do app (public/caps) opcional e a tela final de
// sempre. Montado por tools/montar.py a partir de um roteiro (kit/roteiros/), que grava
// src/dica.gen.json e a narração em public/novas/<id>.wav.

export type DicaSection = {caption: string; sub?: string; image?: string; frames: number; big?: boolean};
export type DicaVideo = {sections: DicaSection[]; end: {line?: string; dur?: number}; audio?: string};
export const DICAS = gen as unknown as Record<string, DicaVideo>;
export const dicaFrames = (v: DicaVideo) =>
  v.sections.reduce((a, s) => a + s.frames, 0) + Math.round((v.end.dur ?? 3) * 30);

const IOS = 2556 / 1180;
const AND = 2340 / 1080;

const Moment: React.FC<{s: DicaSection; last: boolean}> = ({s, last}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inn = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 12});
  const subIn = spring({frame: f - 6, fps, config: {damping: 200}, durationInFrames: 14});
  const ph = spring({frame: f - 4, fps, config: {damping: 18, stiffness: 120}, durationInFrames: 20});
  const out = last ? 1 : interpolate(f, [s.frames - 6, s.frames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const longest = Math.max(...s.caption.split('\n').map((l) => l.length));
  const base = s.image ? 84 : s.big ? 120 : 100;
  // cabe a linha mais longa em ~920 px (Fraunces 800 ≈ 0,62 em por letra, com folga)
  const size = Math.max(56, Math.min(base, Math.round(920 / (longest * 0.62))));
  const android = s.image?.startsWith('clean_A_');
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', left: 70, right: 70, top: s.image ? 230 : 0, bottom: s.image ? undefined : 120,
        display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: s.image ? 'flex-start' : 'center',
        textAlign: 'center'}}>
        <div style={{width: 90, height: 9, borderRadius: 5, background: C.sun, marginBottom: 36, opacity: inn}} />
        <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: size, lineHeight: 1.07, color: C.cream, letterSpacing: -1,
          whiteSpace: 'pre-line', opacity: inn, transform: `translateY(${(1 - inn) * 24}px)`}}>{serifText(s.caption, size)}</div>
        {s.sub ? (
          <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 42, lineHeight: 1.3, color: C.cream, opacity: 0.88 * subIn,
            marginTop: 28, maxWidth: 900, textWrap: 'balance'} as React.CSSProperties}>{s.sub}</div>
        ) : null}
      </div>
      {s.image ? (
        <Phone src={s.image} width={460} aspect={android ? AND : IOS} radius={android ? 0.06 : 0.105}
          style={{left: (1080 - 460 - 22) / 2, top: 760 + (1 - ph) * 160, opacity: ph}} />
      ) : null}
    </AbsoluteFill>
  );
};

export const EndCard: React.FC<{line?: string}> = ({line}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const b = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 14});
  const c = spring({frame: f - 6, fps, config: {damping: 200}, durationInFrames: 14});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 120}}>
      <Img src={staticFile('img/app_icon.png')} style={{width: 210, height: 210, borderRadius: 48,
        transform: `scale(${0.85 + 0.15 * b})`, opacity: b, boxShadow: '0 18px 50px rgba(0,0,0,0.4)'}} />
      <Wordmark size={88} style={{marginTop: 34, opacity: b, letterSpacing: 0}} />
      {line ? (
        <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 38, color: C.cream, opacity: 0.9 * b, marginTop: 12}}>{line}</div>
      ) : null}
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 40, color: C.sun, marginTop: 26, opacity: c}}>Grátis e sem anúncios</div>
      <div style={{display: 'flex', gap: 24, marginTop: 38, opacity: c, alignItems: 'center'}}>
        <Img src={staticFile('img/badge-app-store.svg')} style={{height: 84}} />
        <Img src={staticFile('img/badge-google-play.png')} style={{height: 84}} />
      </div>
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 46, color: C.cream, marginTop: 38, opacity: c}}>mercadojunto.com.br</div>
    </AbsoluteFill>
  );
};

export const Dica: React.FC<{id: string}> = ({id}) => {
  useBrandFonts();
  const v = DICAS[id];
  const f = useCurrentFrame();
  let at = 0;
  const parts = v.sections.map((s, i) => {
    const el = (
      <Sequence key={i} from={at} durationInFrames={s.frames}>
        <Moment s={s} last={false} />
      </Sequence>
    );
    at += s.frames;
    return el;
  });
  const head = interpolate(f, [at - 6, at], [0.75, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Background>
      <div style={{position: 'absolute', left: 0, right: 0, top: 80, display: 'flex', justifyContent: 'center', alignItems: 'center',
        gap: 16, opacity: head}}>
        <Img src={staticFile('img/app_icon.png')} style={{width: 56, height: 56, borderRadius: 13}} />
        <Wordmark size={40} style={{letterSpacing: 0}} />
      </div>
      {parts}
      {v.audio ? <Audio src={staticFile(v.audio)} /> : null}
      <Sequence from={at} durationInFrames={Math.round((v.end.dur ?? 3) * 30)}>
        <EndCard line={v.end.line} />
      </Sequence>
    </Background>
  );
};
