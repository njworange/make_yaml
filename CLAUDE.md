# make_yaml 개발 지침

국내 OTT와 TMDB 정보로 Plex용 YAML 메타데이터를 만드는 FlaskFarm 플러그인이다.
원작자 `kihyyo/make_yaml`의 fork이며, 사용자 문서는 [README.md](README.md)에 있다.

- 공통 작업 규칙: `~/.claude/CLAUDE.md`
- Bot Identity 등 로컬 설정: `CLAUDE.local.md` (Git 제외, 커밋 금지)

## 작업 방식

- Claude 단일 에이전트가 설계, 구현, 테스트, commit, push를 수행한다.
- 과거 기록에 남은 4Bot, Moderator, QA, Handoff, 반복 리뷰 절차는 따르지 않는다.
  기술적 결정과 제약만 참고한다.
- 별도 계획서, 중간 보고서, 감사 문서를 만들지 않는다. GPT, Gemini, Agent Teams는 요청이 없으면 호출하지 않는다.
- 작업 시작 시 branch, HEAD, `git status`를 확인한다. 무관한 변경은 보존하고,
  예상과 다른 상태면 checkout/reset/clean으로 정리하지 말고 보고한다.

## 완료 범위

- 일반 기능 개발·버그 수정 요청: 구현 → 테스트 → commit → `origin main` push까지가 기본 완료 범위다.
- 사용자가 읽기 전용, 분석만, commit 금지, push 금지 등을 요청하면 그 제한이 우선한다.
- 테스트 실패 또는 해결되지 않은 중대한 문제가 있으면 push하지 않고 보고한다.
- Force push, 이력 재작성, 무관한 파일 commit은 금지한다. 파일은 경로를 지정해 stage한다.

## 저장소와 브랜치

- 작업 저장소는 `origin`(`njworange/make_yaml`, Public)만 사용한다. 기본 브랜치는 `main`이다.
- `upstream`(`kihyyo/make_yaml`)에는 push, PR, issue 작성을 하지 않는다. 사용자가 요청할 때만 fetch해 참고한다.
- 기존 방식대로 `origin main`에 직접 commit/push한다. 별도 브랜치·PR은 사용자가 요청할 때만 사용한다.
- Commit 메시지는 기존 이력처럼 변경을 설명하는 영어 한 줄로 쓴다. 동작이 바뀌는 릴리스는 `info.yaml`의 `version`을 갱신한다.
- 공개 저장소다. 계정, 쿠키, 토큰, API Key, 실제 OTT 응답 원문을 코드·문서·테스트 fixture·commit에 넣지 않는다.

## 운영 환경 경계

- 운영 FlaskFarm은 CT100에 있다. CT100 직접 접근, 플러그인 설치, 배포, 서비스 재시작은 금지한다.
- push는 배포가 아니다. 운영 반영은 사용자가 직접 한다.
- 운영 DB, 생성된 YAML, Plex 라이브러리, OTT 계정·쿠키 등 운영 데이터를 변경하지 않는다.
- 다른 LXC 접근과 외부 AI 호출은 하지 않는다.

## 구조

- `setup.py`, `mod_main.py`: 플러그인 진입점과 메인 모듈. `info.yaml`: 메타데이터(`package_name: make_yaml`, `require_plugin: support_site`).
- `services/`: 입력 해석, provider 선택, YAML 생성·정규화, schema 검사, TMDB와 OTT별 보조 로직.
- `providers/`: Disney 등 새 provider와 legacy registry.
- `site_*.pyf`, `get_code.pyf`: 원작자가 관리하던 legacy 모듈이다. 내용을 해석하기 어려우므로
  사용자 요청 없이 수정하지 않고, 새 로직은 `services/`나 `providers/`에 둔다.
- `yaml_utils.py`, `templates/`: YAML 보조 함수와 화면 템플릿.

## 호환성 유지

- 대상 호스트는 CT100의 FlaskFarm Python이다. 3.11+ 전용 문법·표준 라이브러리를 쓰지 않는다.
- `package_name`, 메뉴 URI, 템플릿 이름, 기존 설정 키, 생성 YAML의 필드 의미를 바꾸지 않는다.
- 새 설정은 기본값을 두어 기존 설치가 그대로 동작해야 한다.

## 기술적 안전장치 (약화 금지)

- `primary` 의미, 시즌·회차 번호, provider fallback 순서를 바꾸지 않는다.
- 제목, 시즌, 회차, 날짜를 지어내지 않는다. 날짜만 있고 회차 제목이 없을 때 날짜 표시 제목만 추가한다.
- 한국어가 아닌 결과로는 YAML을 만들지 않는 기존 규칙을 유지한다.
- 요청한 프로그램과 시즌이 확인된 경우에만 해당 범위의 YAML을 만든다.
- 진단 기능은 일회성·백그라운드로 두고, 응답 원문이나 인증 정보를 로그에 남기지 않는다.
- OTT 네트워크 호출 실패는 다른 provider나 기존 fallback으로 넘기되, 실패를 성공으로 기록하지 않는다.

## 테스트

```bash
python3 -B -m unittest discover -s tests -v
```

- `tests/test_export_boundary.py`는 합성 fixture로 정규화, provider, 날짜 처리, fallback 순서를 검사한다.
  실제 OTT 응답, 계정, `.pyf`, FlaskFarm 통합 검증을 대체하지 않는다. PyYAML이 필요하다.
- 검증은 위험도에 비례한다. 문서만 바꾸면 diff 확인으로 충분하다. 버그 수정은 회귀 테스트를 추가한다.
- 실제 OTT 조회와 FlaskFarm 로드는 로컬에서 검증할 수 없다. 검증하지 못한 항목은 완료 보고에 명시한다.
- Commit 전 `git diff --stat`으로 의도하지 않은 파일이 없는지 확인한다.

## 완료 보고

실제로 수행한 것(테스트, commit 해시, push 여부)과 수행하지 않은 것(운영 미검증 항목, skip된 테스트)을
한국어로 간결하게 보고한다.
