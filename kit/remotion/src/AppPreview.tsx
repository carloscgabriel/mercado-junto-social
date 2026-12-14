import React from 'react';
import {
  AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile,
  useCurrentFrame, useVideoConfig, Easing,
} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';

// Prévia da App Store (6,1"–6,9"): 886 x 1920, 30 fps, até 30 s.
// Só imagens do próprio app (iPhone), com legendas.

type Clip = {src: string; frames: number};
type Section = {caption: string; sub?: string; clips: Clip[]};

export const SECTIONS: Section[] = [
  {caption: 'O que um adiciona,\naparece para todos', sub: 'Na hora, no celular de cada um', clips: [{src: 's1_sync', frames: 120}]},
  {caption: 'Cadastre com\numa foto', sub: 'Ou busque entre milhares de produtos', clips: [
    {src: 's2_foto', frames: 115}, {src: 's2_nome', frames: 75}, {src: 's2_lista', frames: 31}]},
  {caption: 'Pegou no mercado?\nSome da lista de todos', sub: 'E, se errar, é só desfazer', clips: [{src: 's3_remove', frames: 134}]},
  {caption: 'Chame quem compra\ncom você por um link', sub: 'A pessoa toca no link e pede para entrar', clips: [
    {src: 's4_convite', frames: 150}, {src: 's4_entrou', frames: 85}]},
  {caption: 'Você decide quem\npode editar', sub: 'As permissões valem na hora', clips: [{src: 's5_perm', frames: 108}]},
];
export const END_FRAMES = 69;
export const PREVIEW_FRAMES = SECTIONS.reduce((a, s) => a + s.clips.reduce((b, c) => b + c.frames, 0), 0) + END_FRAMES;

const W = 886;
const SCREEN_W = 720;
const SCREEN_H = 1561;
const SCREEN_X = (W - SCREEN_W) / 2;
const SCREEN_Y = 332;

const Caption: React.FC<{text: string; sub?: string; dur: number}> = ({text, sub, dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inn = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 14});
  const out = interpolate(f, [dur - 6, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const subIn = spring({frame: f - 6, fps, config: {damping: 200}, durationInFrames: 14});
  return (
    <div style={{position: 'absolute', left: 48, right: 48, top: 0, height: SCREEN_Y, display: 'flex',
      flexDirection: 'column', justifyContent: 'center', alignItems: 'center', textAlign: 'center', opacity: out}}>
      <div style={{width: 64, height: 6, borderRadius: 3, background: C.sun, marginBottom: 22,
        transform: `scaleX(${inn})`}} />
      <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: 58, lineHeight: 1.08, color: C.cream,
        letterSpacing: -0.5, whiteSpace: 'pre-line', opacity: inn, transform: `translateY(${(1 - inn) * 24}px)`}}>{serifText(text, 58)}</div>
      {sub ? (
        <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 30, color: C.cream, marginTop: 14,
          opacity: 0.82 * subIn, transform: `translateY(${(1 - subIn) * 16}px)`}}>{sub}</div>
      ) : null}
    </div>
  );
};

const Screen: React.FC<{children: React.ReactNode; punch?: boolean}> = ({children, punch}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = punch ? interpolate(spring({frame: f, fps, config: {damping: 200}, durationInFrames: 12}), [0, 1], [1.025, 1]) : 1;
  return (
    <div style={{position: 'absolute', left: SCREEN_X, top: SCREEN_Y, width: SCREEN_W, height: SCREEN_H,
      borderRadius: 46, overflow: 'hidden', transform: `scale(${s})`,
      boxShadow: '0 30px 80px rgba(0,0,0,0.45), 0 0 0 2px rgba(255,255,255,0.10)'}}>
      {children}
    </div>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 14});
  const b = spring({frame: f - 5, fps, config: {damping: 200}, durationInFrames: 16});
  const blur = interpolate(f, [0, 12], [0, 18], {extrapolateRight: 'clamp', easing: Easing.out(Easing.quad)});
  return (
    <AbsoluteFill>
      <Screen>
        <Img src={staticFile('clips/s5_last.png')} style={{width: SCREEN_W, height: SCREEN_H, filter: `blur(${blur}px)`}} />
        <AbsoluteFill style={{background: C.pine, opacity: 0.78 * a}} />
      </Screen>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingTop: 120}}>
        <Img src={staticFile('img/app_icon.png')} style={{width: 210, height: 210, borderRadius: 48,
          transform: `scale(${0.85 + 0.15 * b})`, opacity: b, boxShadow: '0 18px 50px rgba(0,0,0,0.4)'}} />
        <Wordmark size={70} style={{marginTop: 36, opacity: b, letterSpacing: 0}} />
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 34, color: C.sun, marginTop: 14, opacity: b}}>Grátis e sem anúncios</div>
        <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 28, color: C.cream, opacity: 0.8 * b, marginTop: 10}}>A lista de compras da casa toda</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const AppPreview: React.FC = () => {
  useBrandFonts();
  let at = 0;
  const seqs: React.ReactNode[] = [];
  SECTIONS.forEach((sec, si) => {
    const dur = sec.clips.reduce((a, c) => a + c.frames, 0);
    seqs.push(
      <Sequence key={'cap' + si} from={at} durationInFrames={dur}>
        <Caption text={sec.caption} sub={sec.sub} dur={dur} />
      </Sequence>
    );
    let cAt = at;
    sec.clips.forEach((c, ci) => {
      seqs.push(
        <Sequence key={c.src} from={cAt} durationInFrames={c.frames}>
          <Screen punch={ci === 0}>
            <OffthreadVideo src={staticFile(`clips/${c.src}.mp4`)} muted style={{width: SCREEN_W, height: SCREEN_H}} />
          </Screen>
        </Sequence>
      );
      cAt += c.frames;
    });
    at += dur;
  });
  return (
    <Background>
      {seqs}
      <Sequence from={at} durationInFrames={END_FRAMES}>
        <EndCard />
      </Sequence>
    </Background>
  );
};
