import React from 'react';
import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Background, C, SANS, useBrandFonts} from './brand';
import {EndCard} from './Dica';
import gen from './esquete.gen.json';

// Esquete de IA (Reels, TikTok): 1080 x 1920, 30 fps. O clipe gerado ocupa a tela inteira, com
// legendas em caixas claras (para quem assiste sem som) e a tela final de sempre, curta.
// Montado por tools/montar_esquete.py a partir de um roteiro (kit/roteiros/, tipo "esquete-ia"),
// que grava src/esquete.gen.json e a trilha (clipe + narração, -16 LUFS) em public/novas/<id>.wav.

export type Legenda = {texto: string; onde: 'topo' | 'baixo'; de: number; ate: number};
export type EsqueteVideo = {
  clip: string;        // arquivo em public/ (ex.: novas/<id>_clip.mp4)
  de: number;          // início do trecho usado do clipe, em s
  dur: number;         // duração do trecho, em s
  congela?: number;    // s de quadro congelado no fim do trecho (opcional)
  legendas: Legenda[]; // tempos em s, contados do início da peça
  end: {line?: string; dur: number};
  audio: string;       // trilha completa em public/
};
export const ESQUETES = gen as unknown as Record<string, EsqueteVideo>;
export const esqueteFrames = (v: EsqueteVideo) => Math.round((v.dur + (v.congela ?? 0) + v.end.dur) * 30);

const Caixa: React.FC<{l: Legenda}> = ({l}) => {
  const f = useCurrentFrame();
  const len = Math.round((l.ate - l.de) * 30);
  const op = interpolate(f, [0, 4, len - 4, len], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const topo = l.onde === 'topo';
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: topo ? 'flex-start' : 'flex-end',
      paddingTop: topo ? 170 : 0, paddingBottom: topo ? 0 : 330}}>
      <div style={{maxWidth: 900, background: topo ? C.paper : C.ink, color: topo ? C.ink : C.paper, opacity: op,
        fontFamily: SANS, fontWeight: 700, fontSize: topo ? 54 : 50, lineHeight: 1.22, textAlign: 'center',
        padding: '18px 32px', borderRadius: 20, boxShadow: '0 10px 30px rgba(0,0,0,0.35)', whiteSpace: 'pre-line',
        textWrap: 'balance'} as React.CSSProperties}>{l.texto}</div>
    </AbsoluteFill>
  );
};

export const Esquete: React.FC<{id: string}> = ({id}) => {
  useBrandFonts();
  const v = ESQUETES[id];
  const clipF = Math.round(v.dur * 30);
  const holdF = Math.round((v.congela ?? 0) * 30);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={clipF}>
        <OffthreadVideo src={staticFile(v.clip)} startFrom={Math.round(v.de * 30)} muted
          style={{width: 1080, height: 1920, objectFit: 'cover'}} />
      </Sequence>
      {holdF ? (
        <Sequence from={clipF} durationInFrames={holdF}>
          <OffthreadVideo src={staticFile(v.clip)} startFrom={Math.round((v.de + v.dur) * 30) - 1} muted playbackRate={0.0001}
            style={{width: 1080, height: 1920, objectFit: 'cover'}} />
        </Sequence>
      ) : null}
      {v.legendas.map((l, i) => (
        <Sequence key={i} from={Math.round(l.de * 30)} durationInFrames={Math.round((l.ate - l.de) * 30)}>
          <Caixa l={l} />
        </Sequence>
      ))}
      <Sequence from={clipF + holdF} durationInFrames={Math.round(v.end.dur * 30)}>
        <Background>
          <EndCard line={v.end.line} />
        </Background>
      </Sequence>
      <Audio src={staticFile(v.audio)} />
    </AbsoluteFill>
  );
};
