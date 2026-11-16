/** 캐릭터 3D — 2D SVG 캐릭터(`Character.tsx`)를 세운 것.
 *
 *  **디자인 정본은 여전히 `Character.tsx` 의 주석이다.** 4등신 · 턱이 좁은 얼굴 ·
 *  가는 팔다리, 그리고 의상 다섯(스카프 · 허리에 묶은 옷 · 손가락 없는 장갑 ·
 *  걷어올린 바지 · 끈 부츠). 모델은 `app/assets3d/life_boy.blend` 가 정본이고
 *  `public/character.glb` 는 그 내보내기다.
 *
 *  **왜 SVG 안(`<foreignObject>`)에 넣나** — 캐릭터는 혼자 서 있지 않다. 장면의
 *  시차 그룹 안에 있고, 좁은 화면에서는 `.home-actor` 가 위로 비켜 준다
 *  (theme.css). 캔버스를 바깥에 겹치면 그 변환을 **전부 손으로 다시 계산**해야
 *  하고, 한쪽만 바뀌면 조용히 어긋난다. 안에 넣으면 따라온다.
 *
 *  **왜 애니메이션 클립이 아니라 모프 값인가** — glb 에는 `blink`·`breathe`
 *  모프 타깃만 들어 있다. 깜빡임은 간격이 일정하면 기계로 보여서, 고정 클립
 *  대신 여기서 불규칙하게 준다. 숨은 4.2초로 SVG 시절 `home-breathe` 와 맞춘다.
 *
 *  **three 는 동적으로 받는다.** 정적으로 import 하면 앱 메인 청크가 gzip 기준
 *  340KB 늘어난다 — 홈을 보지 않는 사람도, 첫 그림이 나오기 전에 전부 받는다.
 *  나눠 두면 껍데기가 먼저 뜨고 그동안 2D 캐릭터가 자리를 지킨다.
 */

import {useEffect, useRef} from 'react';
import type * as THREE from 'three';

/** SVG 사용자 좌표에서 캐릭터가 차지하는 칸. `Home.tsx` 의 L·G 기준이다.
 *  dy 가 -382 이고 h 가 392 이므로 발은 칸 바닥에서 10 만큼 위에 선다. */
export const ACTOR_BOX = {w: 250, h: 392, dx: -125, dy: -382};
/** 2D 캐릭터의 키(SVG 단위) — 발바닥 0 에서 머리칼 끝 -347. */
const SVG_CHAR_H = 347;
/** 3D 모델의 키(m). `life_boy.blend` 가 이 값으로 세워져 있다. */
const MODEL_H = 1.388;

const BREATHE_SEC = 4.2;      // SVG 시절 home-breathe 와 같은 주기
const BLINK_CLOSE = 0.09;     // 감기는 데 걸리는 시간(초)
const BLINK_OPEN = 0.13;
const BLINK_GAP = [3.2, 7.4]; // 다음 깜빡임까지

type Three = typeof THREE;
type LoaderCtor = new () => {
  load: (
    url: string,
    ok: (gltf: {scene: THREE.Object3D}) => void,
    progress?: unknown,
    fail?: (e: unknown) => void,
  ) => void;
};

export default function Character3D({scale, onReady}: {scale: number; onReady?: () => void}) {
  const host = useRef<HTMLDivElement>(null);
  // 콜백은 매번 새 함수로 들어온다. effect 가 그걸 의존하면 WebGL 컨텍스트가
  // 렌더마다 다시 만들어진다 — ref 로 받아 effect 는 한 번만 돈다.
  const readyCb = useRef(onReady);
  readyCb.current = onReady;
  // 화면 배율은 매 프레임 쓰지 않는다 — 바뀔 때만 읽어 캔버스 해상도에 반영한다.
  const scaleRef = useRef(scale);
  scaleRef.current = scale;

  useEffect(() => {
    const el = host.current;
    if (!el) return;

    let stop: (() => void) | undefined;
    let cancelled = false;

    (async () => {
      const [three, loaders] = await Promise.all([
        import('three'),
        import('three/examples/jsm/loaders/GLTFLoader.js'),
      ]);
      if (cancelled) return;
      stop = mount(el, three, loaders.GLTFLoader as unknown as LoaderCtor,
                   scaleRef, readyCb);
    })().catch(err => console.warn('[Character3D] 3D 를 띄우지 못했습니다', err));

    return () => { cancelled = true; stop?.(); };
  }, []);

  return <div ref={host} style={{width: '100%', height: '100%'}}/>;
}

function mount(
  el: HTMLDivElement,
  T: Three,
  GLTFLoader: LoaderCtor,
  scaleRef: {current: number},
  readyCb: {current: (() => void) | undefined},
) {
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const renderer = new T.WebGLRenderer({alpha: true, antialias: true});
    renderer.setClearAlpha(0);
    renderer.outputColorSpace = T.SRGBColorSpace;
    // ACES 는 밝은 쪽을 눌러 준다. 장면이 거의 검은 배경이라 그대로 두면
    // 캐릭터가 바닥 어둠에 묻힌다 — 2D 때는 림라이트로 떠 있었다.
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.55;
    el.appendChild(renderer.domElement);
    renderer.domElement.style.width = '100%';
    renderer.domElement.style.height = '100%';
    renderer.domElement.style.display = 'block';

    const scene = new T.Scene();

    // 축 주의 — 블렌더는 Z 가 위지만 **glTF 는 Y 가 위다.** 내보내면서 바뀐다.
    // 블렌더 기준으로 카메라를 두면 캐릭터를 아래에서 비스듬히 보게 된다
    // (실제로 그렇게 잘려 나왔다). 모델은 Y 로 서 있고 +Z 를 바라본다.
    //
    // 프레이밍은 눈대중하지 않는다. 2D 캐릭터가 이 칸에서 차지하던 비율
    // (키 347 / 칸 392, 발은 바닥에서 10)을 그대로 맞춘다.
    const FRAME_H = MODEL_H * ACTOR_BOX.h / SVG_CHAR_H;        // 보이는 세로 범위(m)
    const fov = 26;
    const dist = (FRAME_H / 2) / Math.tan((fov / 2) * Math.PI / 180);
    const centreY = FRAME_H / 2 - (ACTOR_BOX.h + ACTOR_BOX.dy) / ACTOR_BOX.h * FRAME_H;
    const camera = new T.PerspectiveCamera(fov, ACTOR_BOX.w / ACTOR_BOX.h, 0.1, 30);
    camera.position.set(0, centreY, dist);
    camera.lookAt(0, centreY, 0);

    // 빛은 길 쪽(오른쪽)에서 온다 — 장면의 glow 와 SVG 림라이트가 그렇게 돼 있다.
    const key = new T.DirectionalLight(0xffe8c8, 3.4);
    key.position.set(2.2, 2.8, 2.6);
    scene.add(key);
    const rim = new T.DirectionalLight(0xe3bd72, 3.2);   // 길 쪽에서 오는 림라이트
    rim.position.set(3.0, 1.6, -1.8);
    scene.add(rim);
    const fill = new T.DirectionalLight(0x8fc2d6, 0.9);
    fill.position.set(-2.8, 0.8, 1.6);
    scene.add(fill);
    scene.add(new T.HemisphereLight(0xbfe4d2, 0x16262f, 1.1));
    scene.add(new T.AmbientLight(0xffffff, 0.35));

    let mesh: THREE.Mesh | null = null;
    let iBlink = -1;
    let iBreathe = -1;
    let frame = 0;
    let disposed = false;

    const loader = new GLTFLoader();
    loader.load(
      `${import.meta.env.BASE_URL}character.glb`,
      gltf => {
        if (disposed) {
          gltf.scene.traverse(o => disposeNode(o));
          return;
        }
        gltf.scene.traverse(o => {
          const m = o as THREE.Mesh;
          if (!m.isMesh) return;
          if (m.morphTargetDictionary && mesh === null) {
            mesh = m;
            const d = m.morphTargetDictionary;
            iBlink = d.blink ?? -1;
            iBreathe = d.breathe ?? -1;
          }
        });
        scene.add(gltf.scene);
        draw(0);
        readyCb.current?.();
      },
      undefined,
      err => console.warn('[Character3D] glb 를 읽지 못했습니다', err),
    );

    // ── 크기 ──────────────────────────────────────────────────────────
    // 캔버스는 SVG 안에 있어 화면 배율만큼 늘어난다. 그만큼 더 촘촘히 그려야
    // 흐려지지 않는다. 다만 상한을 둔다 — 큰 화면에서 픽셀이 제곱으로 는다.
    function resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const k = Math.min(Math.max(scaleRef.current, 0.5), 2.2) * dpr;
      renderer.setPixelRatio(1);
      renderer.setSize(Math.round(ACTOR_BOX.w * k), Math.round(ACTOR_BOX.h * k), false);
      camera.aspect = ACTOR_BOX.w / ACTOR_BOX.h;
      camera.updateProjectionMatrix();
    }
    resize();

    // ── 애니메이션 ────────────────────────────────────────────────────
    let t0 = performance.now();
    let blinkAt = t0 / 1000 + rand(BLINK_GAP[0], BLINK_GAP[1]);
    let running = true;

    function blinkValue(t: number) {
      const d = t - blinkAt;
      if (d < 0) return 0;
      if (d < BLINK_CLOSE) return d / BLINK_CLOSE;
      if (d < BLINK_CLOSE + BLINK_OPEN) return 1 - (d - BLINK_CLOSE) / BLINK_OPEN;
      blinkAt = t + rand(BLINK_GAP[0], BLINK_GAP[1]);
      return 0;
    }

    function draw(t: number) {
      if (mesh?.morphTargetInfluences) {
        const inf = mesh.morphTargetInfluences;
        if (iBreathe >= 0) {
          inf[iBreathe] = still ? 0.35
            : 0.5 - 0.5 * Math.cos((t / BREATHE_SEC) * Math.PI * 2);
        }
        if (iBlink >= 0) inf[iBlink] = still ? 0 : blinkValue(t);
      }
      renderer.render(scene, camera);
    }

    function loop(now: number) {
      frame = requestAnimationFrame(loop);
      if (!running) return;
      draw((now - t0) / 1000);
    }
    if (still) {
      draw(0);
    } else {
      frame = requestAnimationFrame(loop);
    }

    // 화면 밖이거나 탭이 가려져 있으면 그리지 않는다
    const io = new IntersectionObserver(e => { running = e[0].isIntersecting; }, {threshold: 0.01});
    io.observe(el);
    const onVis = () => { running = !document.hidden; };
    document.addEventListener('visibilitychange', onVis);
    const ro = new ResizeObserver(resize);
    ro.observe(el);

    return () => {
      disposed = true;
      cancelAnimationFrame(frame);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener('visibilitychange', onVis);
      scene.traverse(o => disposeNode(o));
      renderer.dispose();
      renderer.domElement.remove();
    };
}

function rand(a: number, b: number) {
  return a + Math.random() * (b - a);
}

function disposeNode(o: THREE.Object3D) {
  const m = o as THREE.Mesh;
  if (!m.isMesh) return;
  m.geometry?.dispose();
  const mats = Array.isArray(m.material) ? m.material : [m.material];
  for (const mat of mats) {
    if (!mat) continue;
    for (const v of Object.values(mat)) {
      if (v && (v as THREE.Texture).isTexture) (v as THREE.Texture).dispose();
    }
    mat.dispose();
  }
}
