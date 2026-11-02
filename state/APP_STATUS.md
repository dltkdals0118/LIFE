# 웹 앱 진행

**2026-11-02: 배포됐다. https://dltkdals0118.github.io/LIFE/ 에서 동작한다.**

| 배포 검증 (직접확인 2026-11-02) | |
|---|---|
| 사이트 루트 | **200** — 앱 HTML |
| `/state/STATUS.md` · `/reality/facts.json` · `/AGENTS.md` | **404** — **개인 기록이 사이트에서 사라졌다** |
| 번들 | 200 · 586KB. Supabase URL·publishable key **주입 확인**, 비밀값 없음 |
| Supabase | 테이블 2개·함수 1개 생성됨. anon 접근은 `42501`로 **차단**(없는 테이블의 `PGRST205`와 대조해 확인) |
| CI | Actions `Deploy LIFE app` **success** — 테스트 8/8, 빌드 379ms |

**Pages 가 저장소 전체 대신 `app/dist` 만 서브한다.** 저장소 파일은 GitHub 에서 여전히 공개다(FACT-0177).

| | |
|---|---|
| 코드 | `app/` — Vite + React 19 + TypeScript. 다른 세션이 `%TEMP%` 에서 작업한 것을 옮겼다 |
| 설계 | 공개본 [docs/app/DESIGN.md](../docs/app/DESIGN.md) · 실제 수치가 든 사본 `docs/LIFE_APP_DESIGN.md`(로컬) |
| 테스트 | 단위·DB **8개 통과**(vitest + PGlite RLS) · e2e **8개 통과**(Playwright, desktop·mobile) |
| 빌드 | 통과. `dist` 621KB (JS 594KB / gzip 172KB) — 코드 분할은 아직 안 했다 |
| 배포 | `.github/workflows/deploy-app.yml` — `app/**` 변경 시 test → build → Pages. **`app/dist` 만 올린다** |
| 동기화 | 이메일 OTP 로그인 · IndexedDB 기기 저장 · `save_life_workspace` 충돌 감지. **Supabase 프로젝트 미연결** |

## Supabase 연결 (2026-11-02)
| | |
|---|---|
| 프로젝트 | `iqqugnixqnqmwduslwme.supabase.co` — **살아 있다**(GoTrue v2.197.0 응답, 직접확인) |
| 키 | 공개 **publishable key**. `app/.env`(gitignore) + Actions **Variables** 에 등록됨 |
| 번들 | 빌드 결과에 URL·publishable key 만 들어간다. 비밀 키는 없다(직접확인) |
| **막힌 것** | **테이블·함수가 아직 없다.** `life_workspaces` 조회가 `PGRST205`, RPC 가 `PGRST202` |

**사람이 해야 하는 것**: Supabase SQL Editor 에서 [`app/supabase/schema.sql`](../app/supabase/schema.sql) 을 한 번 실행한다.
우리에게는 service role key 가 없어 DDL 을 실행할 수 없다 — **그래야 로그인·두 기기 동기화가 동작한다.**
그전까지 앱은 **기기 저장(IndexedDB)만으로 정상 동작**하고, e2e 동기화 테스트는 라우트 모킹으로 통과한다.

## 공개 원격에 올리는 방법
`main` 에는 개인 기록이 섞여 있어 **통째로 push 하지 않는다**(아래 경계).
앱 전용 브랜치 **`public-app`** 이 `origin/main` 위에 앱 변경만 얹은 것이고, 이것만 올린다.
```
git push origin public-app:main
```

## 지켜야 하는 경계
**개인 기록이 들어 있는 로컬 브랜치를 공개 원격에 통째로 push 하지 않는다. 앱 변경만 반영한다.**
2026-11-02 에도 이 경계를 지켰다 — `app/` 과 `.github/` 만 `public-app` 에 담고
`reality/facts.json`(FACT-0173~0177)·`execution/`·`decisions/` 의 새 기록은 로컬 `main` 에 두었다.

저장소는 **PUBLIC 이고 본인이 그 상태를 유지하기로 했다**(FACT-0177).
다만 Pages 가 워크플로 배포로 바뀌면 **사이트에서는 앱만 보인다** — 저장소 파일은 GitHub 에서 여전히 공개다.

## 코드 분할 — 시도했고 보류했다 (2026-11-02)
`manualChunks` 로 react·supabase 를 가르려다 **빌드가 네이티브 크래시**했다(rolldown Go runtime panic).
Vite 8 은 rolldown 기반이라 rollup 의 `manualChunks` 가 그대로 듣지 않는다.
**되돌렸고 다시 시도하지 않는다** — 단일 페이지라 첫 화면에 전부 필요해 분할 이득이 작고,
gzip 172KB 는 동작에 문제가 없다. 다시 한다면 `build.rolldownOptions.output.advancedChunks` 쪽이다.

## 로컬 테스트가 가끔 죽는다 — 코드 문제가 아니다
`src/database.test.ts`(PGlite = WASM Postgres)가 메모리 압박에서 **exit 134**로 죽는다.
**같은 커밋이 CI 에서는 8/8 통과한다**(Actions 로그 직접확인). 브라우저를 많이 띄운 상태에서 재현된다.
로컬에서 막히면 `npx vitest run --no-file-parallelism` 또는 다른 앱을 닫고 다시 돌린다.

## 다음
1. **두 기기 실연동 검증** — PC·휴대폰에서 같은 이메일로 로그인해 퀘스트가 건너가는지
2. `private_raw/life-app-import.json` 으로 실제 기록 가져오기 — **로컬에서만**, 공개 빌드에 넣지 않는다
3. 워크플로의 Node 20 deprecation 경고(actions/checkout@v4 등) 정리
