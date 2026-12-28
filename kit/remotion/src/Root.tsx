import React from 'react';
import {Composition, Still} from 'remotion';
import {AppPreview, PREVIEW_FRAMES} from './AppPreview';
import {Screenshot, SHOTS} from './Screenshot';
import {FeatureGraphic, PlayShot, PLAY_SHOTS} from './PlayShot';
import {Split, SPLIT_IDS, splitFrames, Video, videoFrames} from './Split';
import {Dica, DICAS, dicaFrames} from './Dica';
import {BannerYouTube, CapaFacebook} from './Capa';
import posts from './posts.gen.json';
import remix from './remix.gen.json';

// Kit das redes: montagens novas a partir dos trechos de V1/V2/V3 (remix-<id>),
// vídeos de dica (dica-<id>), posts de imagem (post-<id>) e capas dos perfis.
const REMIX = remix as unknown as Record<string, Video>;
const POSTS = posts as unknown as Record<string, React.ComponentProps<typeof Slide>>;
import {Slide, SLIDES} from './Carousel';
import {Poster} from './Poster';
import {Esquete, ESQUETES, esqueteFrames} from './Esquete';
import {ListaMemeSlide, ListaSlide} from './ListaMeme';
import {Conversa, CONVERSAS, conversaFrames} from './Conversa';
import listas from './listas.gen.json';
const LISTAS = listas as unknown as Record<string, {slides: ListaSlide[]}>;

export const Root: React.FC = () => (
  <>
    <Composition id="AppPreview" component={AppPreview} durationInFrames={PREVIEW_FRAMES} fps={30} width={886} height={1920} />
    {SHOTS.map((s, i) => (
      <React.Fragment key={i}>
        <Still id={`ios-m-${i + 1}`} component={Screenshot} width={1179} height={2556} defaultProps={s} />
        <Still id={`ios-l-${i + 1}`} component={Screenshot} width={1320} height={2868} defaultProps={s} />
      </React.Fragment>
    ))}
    {PLAY_SHOTS.map((s, i) => (
      <Still key={'p' + i} id={`play-${i + 1}`} component={PlayShot} width={1080} height={1920} defaultProps={s} />
    ))}
    <Still id="play-feature" component={FeatureGraphic} width={1024} height={500} />
    {SLIDES.map((s) => (
      <Still key={'c' + s.n} id={`carrossel-${s.n}`} component={Slide} width={1080} height={1350} defaultProps={s} />
    ))}
    <Still id="cartaz-a4" component={Poster} width={2480} height={3508} />
    {/* V1 longo para a página da Google Play: na tela final, só o selo da Play */}
    <Composition id="V1-30-play" component={Split} durationInFrames={splitFrames('V1_30')} fps={30} width={1080} height={1920} defaultProps={{id: 'V1_30', playOnly: true}} />
    {Object.keys(REMIX).map((id) => (
      <Composition key={'r' + id} id={`remix-${id}`} component={Split} durationInFrames={videoFrames(REMIX[id])} fps={30} width={1080}
        height={1920} defaultProps={{id, video: REMIX[id]}} />
    ))}
    {Object.keys(DICAS).map((id) => (
      <Composition key={'d' + id} id={`dica-${id}`} component={Dica} durationInFrames={dicaFrames(DICAS[id])} fps={30} width={1080}
        height={1920} defaultProps={{id}} />
    ))}
    {Object.keys(POSTS).map((id) => (
      <Still key={'p' + id} id={`post-${id}`} component={Slide} width={1080} height={1350} defaultProps={POSTS[id]} />
    ))}
    {Object.keys(LISTAS).flatMap((id) => LISTAS[id].slides.map((sl, i) => (
      <Still key={`l${id}${i}`} id={`lista-${id}-${i + 1}`} component={ListaMemeSlide} width={1080} height={1350}
        defaultProps={{...sl, n: i + 1, total: LISTAS[id].slides.length}} />
    )))}
    {Object.keys(ESQUETES).map((id) => (
      <Composition key={'e' + id} id={`esquete-${id}`} component={Esquete} durationInFrames={esqueteFrames(ESQUETES[id])} fps={30}
        width={1080} height={1920} defaultProps={{id}} />
    ))}
    {Object.keys(CONVERSAS).map((id) => (
      <Composition key={'k' + id} id={`conversa-${id}`} component={Conversa} durationInFrames={conversaFrames(CONVERSAS[id])} fps={30}
        width={1080} height={1920} defaultProps={{id}} />
    ))}
    <Still id="capa-facebook" component={CapaFacebook} width={1640} height={624} />
    <Still id="banner-youtube" component={BannerYouTube} width={2560} height={1440} />
    {SPLIT_IDS.map((id) => (
      <Composition key={id} id={id.replace(/_/g, "-")} component={Split} durationInFrames={splitFrames(id)} fps={30} width={1080} height={1920} defaultProps={{id}} />
    ))}
  </>
);
