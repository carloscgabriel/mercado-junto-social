import React from 'react';
import {
  AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile,
  useCurrentFrame, useVideoConfig,
} from 'remotion';
import {Background, C, SANS, SERIF, serifText, useBrandFonts, Wordmark} from './brand';
import gen from './videos.gen.json';

// Vídeos de divulgação em tela dividida (Reels, Status, LinkedIn): 1080 x 1920, 30 fps.
// Gravações reais: Android da Ana à esquerda, iPhone do Pedro à direita. Cada seção é um
// momento da história, com legenda própria; o nome de quem age se acende; toques e a linha
// que muda no outro celular são marcados. Trechos: tools/make_split.py (roteiro em tools/videos.json).

type Side = 'ip' | 'an';
type Tap = {side: Side; frame: number; x: number; y: number};
type Box = {side: Side; f0: number; f1: number; ft: number; rect: number[]; text: string; gone?: boolean; cont?: boolean};
// hold: segura o último quadro do trecho (usado nas montagens novas para caber a narração)
type Part = {cam?: boolean; hold?: boolean; src: string; frames: number; taps: Tap[]; boxes: Box[]};
type Section = {caption: string; sub: string; actor: string; parts: Part[]};
export type Video = {sections: Section[]; end: {line?: string; dur?: number}; labels: Record<Side, [string, string]>;
  narration?: boolean; audio?: string};
const VIDEOS = gen as unknown as Record<string, Video>;

const XFADE = 6;
const endFramesOf = (v: Video) => Math.round((v.end.dur ?? 2.5) * 30);
export const videoFrames = (v: Video) =>
  v.sections.reduce((a, s) => a + s.parts.reduce((b, p) => b + p.frames, 0), 0) + endFramesOf(v);
export const splitFrames = (id: string) => videoFrames(VIDEOS[id]);
export const SPLIT_IDS = Object.keys(VIDEOS);

const PW = 468;
const PH = Math.round((PW * 1560) / 720);
const PY = 505;
const PX: Record<Side, number> = {an: 48, ip: 1080 - 48 - PW};
const BEZEL = 9;

const Caption: React.FC<{text: string; sub?: string; dur: number; last: boolean}> = ({text, sub, dur, last}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inn = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 10});
  const out = last ? 1 : interpolate(f, [dur - 5, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const subIn = spring({frame: f - 5, fps, config: {damping: 200}, durationInFrames: 12});
  const longest = Math.max(...text.split('\n').map((l) => l.length));
  const size = longest > 22 ? Math.max(52, Math.round((66 * 22) / longest)) : 66;
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: 165, height: 285, display: 'flex',
      flexDirection: 'column', justifyContent: 'center', alignItems: 'center', textAlign: 'center', opacity: out}}>
      <div style={{fontFamily: SERIF, fontWeight: 800, fontSize: size, lineHeight: 1.08, color: C.cream,
        letterSpacing: -0.6, whiteSpace: 'pre-line', opacity: inn, transform: `translateY(${(1 - inn) * 18}px)`}}>
        {serifText(text, size)}
      </div>
      {sub ? (
        <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 34, color: C.cream, marginTop: 16,
          opacity: 0.85 * subIn}}>{sub}</div>
      ) : null}
    </div>
  );
};

const PhoneBox: React.FC<{side: Side; children?: React.ReactNode; style?: React.CSSProperties}> = ({side, children, style}) => (
  <div style={{position: 'absolute', left: PX[side] - BEZEL, top: PY - BEZEL, width: PW + 2 * BEZEL, height: PH + 2 * BEZEL,
    borderRadius: 52, background: '#0c1a12', padding: BEZEL, boxSizing: 'border-box',
    boxShadow: '0 30px 70px rgba(0,0,0,0.45), 0 0 0 2px rgba(255,255,255,0.10)', ...style}}>
    <div style={{width: PW, height: PH, borderRadius: 43, overflow: 'hidden', position: 'relative', background: '#fff'}}>
      {children}
    </div>
  </div>
);

// Toque: círculo que se abre no ponto tocado (o iPhone não mostra os toques na gravação).
const TapMark: React.FC<{side: Side; x: number; y: number}> = ({side, x, y}) => {
  const f = useCurrentFrame();
  const r = interpolate(f, [0, 13], [24, 62], {extrapolateRight: 'clamp'});
  const o = interpolate(f, [0, 13], [0.95, 0], {extrapolateRight: 'clamp'});
  const dot = interpolate(f, [0, 2, 5, 8], [0, 0.9, 0.9, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cx = PX[side] + x * PW;
  const cy = PY + y * PH;
  return (
    <>
      <div style={{position: 'absolute', left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, borderRadius: r,
        border: `5px solid ${C.sun}`, opacity: o, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: cx - 20, top: cy - 20, width: 40, height: 40, borderRadius: 20,
        background: C.sun, opacity: dot * 0.75}} />
    </>
  );
};

// Destaque da linha que muda no celular de quem recebe, com selo.
const BoxMark: React.FC<{b: Box}> = ({b}) => {
  const f = useCurrentFrame(); // 0 = b.f0
  const {fps} = useVideoConfig();
  const dur = b.f1 - b.f0;
  const inn = b.cont ? 1 : interpolate(f, [0, 5], [0, 1], {extrapolateRight: 'clamp'});
  const out = interpolate(f, [dur - 6, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const tf = f - (b.ft - b.f0);
  const badge = spring({frame: tf, fps, config: {damping: 13, stiffness: 170}, durationInFrames: 12});
  const pulse = tf >= 0 ? interpolate(tf, [0, 8, 20], [0, 1, 0.35], {extrapolateRight: 'clamp'}) : 0;
  const [x0, y0, x1, y1] = b.rect;
  const left = PX[b.side] + x0 * PW;
  const top = PY + y0 * PH;
  const w = (x1 - x0) * PW;
  const h = (y1 - y0) * PH;
  const above = y0 > 0.12;
  // linha que saiu da lista: a moldura some junto com ela e fica só o selo
  const frameOp = b.gone ? interpolate(tf, [3, 10], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  return (
    <div style={{opacity: inn * out}}>
      <div style={{position: 'absolute', left, top, width: w, height: h, borderRadius: 16, border: `5px solid ${C.sun}`, opacity: frameOp,
        boxSizing: 'border-box', boxShadow: `0 0 ${18 + 26 * pulse}px ${C.sun}, inset 0 0 ${10 * pulse}px ${C.sun}`}} />
      {tf >= 0 && b.text ? (
        <div style={{position: 'absolute', left: left + w / 2 - 200, width: 400, top: above ? top - 50 : top + h + 8,
          display: 'flex', justifyContent: 'center', transform: `scale(${0.5 + 0.5 * badge})`, opacity: badge}}>
          <div style={{background: C.sun, color: C.pine, fontFamily: SANS, fontWeight: 700, fontSize: 28, padding: '8px 22px',
            borderRadius: 30, boxShadow: '0 6px 18px rgba(0,0,0,0.35)', whiteSpace: 'nowrap'}}>✓ {b.text}</div>
        </div>
      ) : null}
    </div>
  );
};

const Label: React.FC<{side: Side; name: string; dev: string; active: number; opacity: number}> = ({side, name, dev, active, opacity}) => (
  <div style={{position: 'absolute', left: PX[side], width: PW, top: PY + PH + BEZEL + 20, display: 'flex',
    justifyContent: 'center', opacity}}>
    <div style={{display: 'flex', alignItems: 'baseline', gap: 12, padding: '8px 24px', borderRadius: 30,
      background: `rgba(240, 185, 74, ${active})`, transition: 'none'}}>
      <span style={{fontFamily: SANS, fontWeight: 700, fontSize: 34, color: active > 0.5 ? C.pine : C.cream}}>{name}</span>
      <span style={{fontFamily: SANS, fontWeight: 500, fontSize: 26, color: active > 0.5 ? C.pine : C.cream, opacity: 0.8}}>{dev}</span>
    </div>
  </div>
);

const EndCard: React.FC<{line?: string; lastIp: string; lastAn: string; playOnly?: boolean}> = ({line, lastIp, lastAn, playOnly}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 12});
  const b = spring({frame: f - 4, fps, config: {damping: 200}, durationInFrames: 14});
  const c = spring({frame: f - 9, fps, config: {damping: 200}, durationInFrames: 14});
  const blur = interpolate(f, [0, 10], [0, 16], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <PhoneBox side="an"><Img src={staticFile(`cenas/${lastAn}`)} style={{width: PW, height: PH, filter: `blur(${blur}px)`}} /></PhoneBox>
      <PhoneBox side="ip"><Img src={staticFile(`cenas/${lastIp}`)} style={{width: PW, height: PH, filter: `blur(${blur}px)`}} /></PhoneBox>
      <AbsoluteFill style={{background: C.pine, opacity: 0.88 * a}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 140}}>
        <Img src={staticFile('img/app_icon.png')} style={{width: 210, height: 210, borderRadius: 48,
          transform: `scale(${0.85 + 0.15 * b})`, opacity: b, boxShadow: '0 18px 50px rgba(0,0,0,0.4)'}} />
        <Wordmark size={88} style={{marginTop: 34, opacity: b, letterSpacing: 0}} />
        {line ? (
          <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 38, color: C.cream, opacity: 0.9 * b, marginTop: 12}}>{line}</div>
        ) : null}
        <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 40, color: C.sun, marginTop: 26, opacity: c}}>Grátis e sem anúncios</div>
        <div style={{display: 'flex', gap: 24, marginTop: 38, opacity: c, alignItems: 'center'}}>
          {playOnly ? null : <Img src={staticFile('img/badge-app-store.svg')} style={{height: 84}} />}
          <Img src={staticFile('img/badge-google-play.png')} style={{height: 84}} />
        </div>
        <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 46, color: C.cream, marginTop: 38, opacity: c}}>mercadojunto.com.br</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Montagens novas (kit das redes): `video` traz as seções escolhidas de V1/V2/V3, com legendas e
// narração novas (tools/montar.py → src/remix.gen.json).
export const Split: React.FC<{id: string; playOnly?: boolean; video?: Video}> = ({id, playOnly, video}) => {
  useBrandFonts();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const v = video ?? VIDEOS[id];
  const intro = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 14});

  const phones: React.ReactNode[] = [];
  const overlays: React.ReactNode[] = [];
  const captions: React.ReactNode[] = [];
  const actorAt: {from: number; to: number; actor: string}[] = [];
  const camRanges: {from: number; to: number}[] = [];
  let at = 0;
  let prev = '';
  let prevCam = false;
  v.sections.forEach((sec, si) => {
    const dur = sec.parts.reduce((a, p) => a + p.frames, 0);
    captions.push(
      <Sequence key={'cap' + si} from={at} durationInFrames={dur}>
        <Caption text={sec.caption} sub={sec.sub} dur={dur} last={si === v.sections.length - 1} />
      </Sequence>
    );
    actorAt.push({from: at, to: at + dur, actor: sec.actor});
    let pAt = at;
    sec.parts.forEach((p, pi) => {
      if (p.hold) {
        // imagem parada no último quadro do trecho anterior, para caber a fala
        phones.push(
          <Sequence key={p.src + 'h' + si + '_' + pi} from={pAt} durationInFrames={p.frames}>
            <PrevStill prev={p.src} prevCam={!!p.cam} />
          </Sequence>
        );
        if (p.cam) camRanges.push({from: pAt, to: pAt + p.frames});
        pAt += p.frames;
        return;
      }
      if (p.cam) {
        // tomada com a câmera, em tela cheia: entra dissolvendo sobre o último quadro do trecho anterior
        // (de uma tomada para outra, corte seco)
        if (prev && !prevCam) {
          phones.push(
            <Sequence key={p.src + 'u' + si + '_' + pi} from={pAt} durationInFrames={XFADE}>
              <PrevStill prev={prev} prevCam={prevCam} />
            </Sequence>
          );
        }
        phones.push(
          <Sequence key={p.src + '_' + si + '_' + pi} from={pAt} durationInFrames={p.frames}>
            <CamLayer src={p.src} fadeIn={!!prev && !prevCam} />
          </Sequence>
        );
        camRanges.push({from: pAt, to: pAt + p.frames});
        prev = p.src;
        prevCam = true;
        pAt += p.frames;
        return;
      }
      phones.push(
        <Sequence key={p.src + '_' + si + '_' + pi} from={pAt} durationInFrames={p.frames}>
          {(['an', 'ip'] as const).map((side) => (
            <PhoneBox key={side} side={side} style={{transform: `translateY(${(1 - intro) * 50}px)`, opacity: intro}}>
              <OffthreadVideo src={staticFile(`cenas/${p.src}_${side}.mp4`)} muted style={{width: PW, height: PH}} />
            </PhoneBox>
          ))}
        </Sequence>
      );
      if (prev) {
        // passagem suave entre trechos: o último quadro do trecho anterior se dissolve
        phones.push(
          <Sequence key={p.src + 'x' + si + '_' + pi} from={pAt} durationInFrames={XFADE}>
            {prevCam ? <CamFadeOut prev={prev} /> : <XFadeLayer prev={prev} />}
          </Sequence>
        );
      }
      p.taps.forEach((t, k) => overlays.push(
        <Sequence key={p.src + 't' + si + '_' + pi + '_' + k} from={pAt + t.frame} durationInFrames={14}>
          <TapMark side={t.side} x={t.x} y={t.y} />
        </Sequence>
      ));
      p.boxes.forEach((b, k) => overlays.push(
        <Sequence key={p.src + 'b' + si + '_' + pi + '_' + k} from={pAt + b.f0} durationInFrames={Math.max(1, b.f1 - b.f0)}>
          <BoxMark b={b} />
        </Sequence>
      ));
      prev = p.src;
      prevCam = false;
      pAt += p.frames;
    });
    at += dur;
  });
  const cur = actorAt.find((a) => f >= a.from && f < a.to);
  const act = (side: Side) => {
    if (!cur || cur.actor !== side) return 0;
    return interpolate(f, [cur.from, cur.from + 6], [0, 1], {extrapolateRight: 'clamp'});
  };
  // nomes e endereço somem durante as tomadas com a câmera
  const camOn = Math.max(0, ...camRanges.map((r) => interpolate(f, [r.from, r.from + XFADE, r.to, r.to + XFADE], [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})));
  const fadeEnd = interpolate(f, [at, at + 8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) * (1 - camOn);
  return (
    <Background>
      {phones}
      {overlays}
      {captions}
      {(['an', 'ip'] as const).map((side) => (
        <Label key={side} side={side} name={v.labels[side][0]} dev={v.labels[side][1]} active={act(side)} opacity={intro * fadeEnd} />
      ))}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1650, display: 'flex', justifyContent: 'center', alignItems: 'center',
        gap: 16, opacity: 0.7 * intro * fadeEnd}}>
        <Img src={staticFile('img/app_icon.png')} style={{width: 48, height: 48, borderRadius: 11}} />
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 32, color: C.cream}}>mercadojunto.com.br</div>
      </div>
      {v.audio ? <Audio src={staticFile(v.audio)} /> : v.narration ? <Audio src={staticFile(`narracao/${id}.wav`)} /> : null}
      <Sequence from={at} durationInFrames={endFramesOf(v)}>
        <EndCard line={v.end.line} lastIp={`${prev}_ip_last.png`} lastAn={`${prev}_an_last.png`} playOnly={playOnly} />
      </Sequence>
    </Background>
  );
};

const XFadeLayer: React.FC<{prev: string}> = ({prev}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, XFADE], [1, 0], {extrapolateRight: 'clamp'});
  return (
    <>
      {(['an', 'ip'] as const).map((side) => (
        <PhoneBox key={side} side={side} style={{opacity: o, boxShadow: 'none'}}>
          <Img src={staticFile(`cenas/${prev}_${side}_last.png`)} style={{width: PW, height: PH}} />
        </PhoneBox>
      ))}
    </>
  );
};

const CamLayer: React.FC<{src: string; fadeIn: boolean}> = ({src, fadeIn}) => {
  const f = useCurrentFrame();
  const o = fadeIn ? interpolate(f, [0, XFADE], [0, 1], {extrapolateRight: 'clamp'}) : 1;
  return (
    <AbsoluteFill style={{opacity: o}}>
      <OffthreadVideo src={staticFile(`cenas/${src}_cam.mp4`)} muted style={{width: 1080, height: 1920}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,40,25,0.72) 0%, rgba(10,40,25,0.45) 22%, rgba(10,40,25,0) 38%)'}} />
    </AbsoluteFill>
  );
};

const PrevStill: React.FC<{prev: string; prevCam: boolean}> = ({prev, prevCam}) =>
  prevCam ? (
    <AbsoluteFill><Img src={staticFile(`cenas/${prev}_cam_last.png`)} style={{width: 1080, height: 1920}} /></AbsoluteFill>
  ) : (
    <>
      {(['an', 'ip'] as const).map((side) => (
        <PhoneBox key={side} side={side} style={{boxShadow: 'none'}}>
          <Img src={staticFile(`cenas/${prev}_${side}_last.png`)} style={{width: PW, height: PH}} />
        </PhoneBox>
      ))}
    </>
  );

const CamFadeOut: React.FC<{prev: string}> = ({prev}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, XFADE], [1, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Img src={staticFile(`cenas/${prev}_cam_last.png`)} style={{width: 1080, height: 1920}} />
    </AbsoluteFill>
  );
};
