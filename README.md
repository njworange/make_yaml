### YAML 생성 플러그인

다음과 TMDB 에 없는 에피소드 정보를 OTT 에서 직접 가져오기 위한 플러그인이다.

기본적으로 TMDB 에서 메인 포스터, 에피소드별 썸네일, 공개날짜, 배우 등 정보는
IMDB/TMDB 쪽에서 잘 등록되는 경우가 많으므로, 이 플러그인은 한국어 에피소드 정보와 국내 OTT 메타데이터를 직접 가져오는 목적에 가깝다.

가져온 정보가 한글이 아닐 경우 만들지 않는다.


######**<우선순위>**

EBSKIDS 를 제외하고 7개의 OTT 를 원하는 순서대로 넣는다.

원치 않는 OTT 는 빼면 된다.

수동으로 찾을 때만 해당하면, 자동화시 내부자막이 있는 파일은 릴정보에 해당하는 OTT 만 검색한다.

외부자막은 국내 OTT 도 검색할 예정이다.


######**<최소 매칭 점수>**

특수문자를 제외하고 매칭된다.

['로앤 오더: 성범죄 전담반', '로앤 오더 성범죄 전담반] 매칭점수는 100점이다.

['로앤 오더 성범죄 전담반', '로 앤 오더 성범죄 전담반'] 매칭점수는 96점이다.

['전생했더니 슬라임이었던 건에 대하여', '전생했더니 슬라임이었던 건에 대하여 OAD'] 매칭점수는 90점이다.

참고해서 취향대로 정한다. 실제 점수는 소수점이다.


######**<통합검색어>**

쇼의 경우는 영화와 달리 제목이 같은 경우가 거의 없어서 특별한 경우를 제외하면 제목만으로 매칭하는데 큰 문제가 없다.

가십걸 (2007), 가십걸 (2021) 같은 경우를 위해 구분자 `|` 를 이용해 연도 정보를 함께 넣을 수 있다.

웨이브, 티빙의 경우 **시즌 1, 시즌 2, 1기, 2기 모두 시즌 1, 2** 로 생성되도록 제작되었다. 특별한 경우는 어쩔 수 없다.

시즌 2 스페셜 같은 경우는 시즌 0 으로 본다.


######**<코드 입력 예시>**

웨이브 https://www.wavve.com/player/vod?programid=F3501_F35000000015 에서 ***F3501_F35000000015***

티빙 https://www.tving.com/contents/P001565742 에서 ***P001565742***

쿠팡플레이 https://www.coupangplay.com/titles/b2a54eec-da58-4dbd-a078-5a3fb624b78e 에서 ***b2a54eec-da58-4dbd-a078-5a3fb624b78e***

넷플릭스 https://www.netflix.com/title/81519223 에서 ***81519223***

디즈니플러스 시리즈 URL https://www.disneyplus.com/ko-kr/series/big-bet/506cEky88AhL 에서 ***506cEky88AhL***

디즈니플러스 entity URL https://www.disneyplus.com/browse/entity-7867281e-e1fb-4356-8ead-946de2a9a795 에서 ***entity-7867281e-e1fb-4356-8ead-946de2a9a795*** 또는 ***7867281e-e1fb-4356-8ead-946de2a9a795***

아마존 프라임 비디오 https://www.primevideo.com/detail/0N3EDITHIBCK6E9G5PPZZQYOGQ/ref=atv_dl_rdr 에서 ***0N3EDITHIBCK6E9G5PPZZQYOGQ***

애플 TV https://tv.apple.com/kr/show/리에종---liaison/umc.cmc.62t13xacr3mxnit5a40g8tkla 에서 ***umc.cmc.62t13xacr3mxnit5a40g8tkla***

EBSKIDS https://anikids.ebs.co.kr/anikids/program/show/10024440 에서 ***10024440***


######**<현재 지원 상태>**

현재 코드 기준으로 정리하면 아래와 같다.

- 웨이브: episode parser 가능
- 티빙: episode parser 가능
- 아마존 프라임 비디오: public parser 기반 episode parser 가능
- 애플 TV: public parser 기반 episode parser 가능
- EBSKIDS: public parser 기반 episode parser 가능
- 넷플릭스: 공개 페이지의 전체 시즌 + TMDB 방영일/11화 이후 보완 (1.0.40부터)
- 디즈니플러스: 공개 페이지의 시즌/회차 + TMDB 방영일/누락 회차 보완 (1.0.41부터, 아래 제한 참고)
- 쿠팡플레이: 비로그인 공개 metadata API 기반 시즌/회차 parser (1.0.34부터)


######**<OTT별 메모>**

- 웨이브, 티빙: 기존 provider 경로 유지. all season 처리 사용.
- 아마존 프라임 비디오: public detail page 기반으로 title, summary, 시즌/에피소드 정보를 가져온다.
- 애플 TV: public page + 공개 메타데이터 기반으로 동작한다. 다중 시즌 수집까지 반영되어 있다.
- EBSKIDS: 공개 program page와 episode detail page JSON-LD 를 사용한다. episode summary 와 날짜 prefix title 이 반영되어 있다.
- 넷플릭스: 공개 페이지에서 전체 시즌의 제목, 줄거리, 썸네일을 읽는다. 시즌당 10화까지만 제공되고 방영일이 없어 TMDB로 보완한다. 아래 1.0.40 항목을 참고한다.
- 디즈니플러스: 공개 entity 페이지의 선택 시즌 + SEO 시즌을 합친다. 페이지에 없는 시즌은 TMDB로 채우고, 채우지 못하면 부분 결과를 저장하지 않는다. 옛 series 코드는 새 주소로 바꿔 읽고 실패하면 legacy로 넘긴다.
- 쿠팡플레이: 공개 작품/시즌별 회차 API 사용. 실패 시 미검증 legacy provider로 fallback하지 않는다.

###### **<넷플릭스 전체 시즌과 TMDB 보완 (1.0.40)>**

로그인 없이 볼 수 있는 `https://www.netflix.com/kr/title/{코드}` 페이지의 데이터를 한 번 읽는다.
제목, 줄거리, 썸네일은 넷플릭스 값을 우선하고, 없는 값만 `support_site`의 TMDB 조회로 채운다.

- 넷플릭스는 시즌당 10화까지만 제공한다. 11화 이후와 모든 회차의 방영일은 TMDB에서 가져온다.
- TMDB 작품은 제목이 같고, 공개 연도가 1년 이내이며, 시즌별 회차 수가 맞는 경우에만 사용한다.
  조건이 같은 작품이 둘 이상이면 사용하지 않는다.
- 페이지에 전체 회차 수가 없는 시즌은 시즌 총 재생 시간으로 회차 수를 추정해 TMDB 회차 수를 검사한다.
  TMDB가 여러 파트를 한 시즌으로 묶은 경우 다른 파트의 회차가 섞이는 것을 막는다.
- 10화 이하 시즌이 TMDB와 맞지 않으면 방영일 없이 저장하고, 완료 메시지에 방영일 없는 회차 수를 표시한다.
- 11화 이후를 채우지 못한 시즌이 있으면 일부만 저장하지 않는다. 기존 legacy provider로 넘기고, 그것도 실패하면 실패로 알린다.
- TMDB 제목과 줄거리는 한국어일 때만 사용한다. 한국어 제목이 없는 회차는 날짜만 표시된다.
- `[마지막회]`는 TMDB에서 종영 또는 취소된 작품의 마지막 시즌이거나 다음 시즌이 있는 경우에만 붙인다.
- 회차 썸네일이 없어도 작품 포스터로 대신하지 않는다.
- 로그의 `NETFLIX_PUBLIC reason=`은 `OK`, `PAGE_UNREADABLE`, `TMDB_NO_MATCH`, `TMDB_SEASON_MISMATCH`,
  `TMDB_UNAVAILABLE`, `EPISODES_INCOMPLETE` 중 하나다. 시즌 번호와 회차 수만 함께 남긴다.

###### **<AppleTV 시즌 처리 수정 (1.0.35)>**

- API의 `seasonNumber=0`은 fetch 단계에서 이미 보존되었으나, 시즌별 그룹화에서 `or 1` 때문에
  시즌 1로 바뀌었다. 그룹화에서도 0을 유지하고, 값이 `None`/누락일 때만 1을 기본값으로 쓴다.
- API 결과가 비어 있거나 예외인 경우, HTML에 실제로 존재하는 모든 시즌 블록을 읽는다.
  첫 HTML 시즌을 추가한 뒤 반복을 중단하던 조건을 제거했다. API 결과가 있으면 기존처럼 API만 사용한다.
- 이것은 HTML에 없는 시즌을 새로 요청하거나 모든 selector 항목의 회차를 확보하는 기능이 아니다.
  기존 API pagination/날짜 보강/회차 번호 처리와 `split_season` 정책은 그대로다.

###### **<티빙 마지막 회 표시와 TMDB 제외 (1.0.42)>**

- 티빙은 티빙 정보만 쓴다. `is_primary` 설정을 켜고 제목으로 검색해도 TMDB로 덮어쓰지 않는다.
- 회차는 1화부터 순서대로 저장한다.
- 티빙 페이지에 종영으로 나오고 종영일이 마지막 회차의 방영일과 같을 때만 `[마지막회]`를 붙인다.
  시즌 하나만 출력할 때 적용하며, 이를 확인하려고 공개 페이지를 한 번 더 읽는다. 확인하지 못하면 표시 없이 저장한다.

###### **<Disney+ 옛 주소와 TMDB 보완 (1.0.41)>**

- `506cEky88AhL` 같은 옛 series 코드는 디즈니+가 알려 주는 새 entity 주소로 바꿔 읽는다. 작품 코드는 입력한 `FD506cEky88AhL`을 유지한다.
  새 주소가 없거나 회차 정보가 불완전하면 기존 legacy provider로 넘긴다.
- 방영일은 TMDB에서 가져온다. TMDB 작품과 시즌을 고르는 기준은 넷플릭스와 같다. 제목, 줄거리, 썸네일은 디즈니+ 값을 우선한다.
- 페이지에는 전체 회차 수가 없다. 선택 시즌은 20화, 나머지 시즌은 24화에서 끊기는 것으로 관찰되어,
  이 수에 닿은 시즌은 TMDB로 회차 수를 확인한다. 확인하지 못하면 그대로 저장하고 완료 메시지에 시즌 번호를 표시한다.
- 페이지에 이름만 있는 시즌은 TMDB의 한국어 정보로 채운다. 회차가 모두 나온 다른 시즌이 TMDB와 맞지 않으면 채우지 않는다.
- 한국어(`ko-kr`)가 아닌 주소를 입력하면 TMDB로 보완하지 않는다.
- 로그의 `DISNEY_PUBLIC reason=`으로 `SEASONS_MISSING`, `SEASON_SIZE_UNKNOWN`, `OLD_CODE_NOT_REDIRECTED`,
  `TMDB_NO_MATCH`, `TMDB_SEASON_MISMATCH`, `TMDB_UNAVAILABLE` 등을 구분한다.

###### **<Disney+ 공개 entity provider (1.0.35)>**

디즈니 코드 입력에는 entity UUID, `entity-<uuid>`, 또는
`https://www.disneyplus.com/ko-kr/browse/entity-<uuid>`를 사용할 수 있다.
raw ID는 한국어 `ko-kr` 페이지를 요청하고, URL 입력은 지정된 locale을 유지한다.
따라서 `/en-jp/` URL은 영어 데이터가 나올 수 있다. 기존 한국어 판정은 우회하지 않으므로
한국어 YAML이 필요하면 raw ID 또는 `/ko-kr/` URL을 사용한다. 다른 언어로 자동 재시도하지 않는다.
작품 코드는 `FD<entity-uuid>`이며 옛 legacy series ID로 추측 변환하지 않는다. 옛 series 코드 입력은 위 1.0.41 규칙을 따른다.

- `__NEXT_DATA__`의 `query.slug`가 요청 entity와 일치하는지 확인하고
  `props.pageProps.stitchDocument.mainContent`의 유일한 `_type=Episodes` 블록을 읽는다.
- `episodes`는 `selectedSeasonId`의 회차이고, `seoSeasons`는 **다른 시즌들의 데이터**를 담을 수 있다.
  실제 확인한 2시즌 작품에서는 selected=시즌 2(2회차), SEO=시즌 1(6회차)이므로
  **한 HTML의 두 배열을 합치면 선언된 두 시즌을 얻을 수 있었다.** `seoSeasons` 길이 1만 보고
  나머지 시즌이 없다고 판단하지 않는다. `?selectedSeasonId=<시즌1 ID>` 확인 요청은 선택 시즌을
  바꾸지 않았으므로 이 파라미터를 시즌 전환 API로 구현하지 않았다.
- 시즌 이름 `Season N` / `시즌 N`, 회차 제목 `S{N}:E{M} 제목` / `시즌 {N}: {M}회 제목`만
  명시적으로 파싱한다. 번호와 원제목을 분리하고 번호 그대로 정렬한다. 0도 보존한다.
  선언된 season ID/번호가 일치해야 하며 임의 재번호 부여, 제목 기반 작품 재검색은 하지 않는다.
  동일 회차의 완전히 동일한 중복은 제거하고, ID/번호/내용 충돌은 전체 실패로 처리한다.
- 선언된 모든 시즌에 회차가 있어야 성공한다(최대 30시즌). 3시즌 이상도 두 배열이 모든 시즌을
  포함하면 파싱 가능하지만, 빠진 시즌은 임의 쿼리로 채우거나 부분 export하지 않는다. 1.0.41부터 TMDB로 먼저 채우고, 채우지 못하면 실패한다.
  시즌별 총 회차 수/별도 pagination 계약은 미확인이므로 시즌 내 전체 히스토리의 완전성을 보장하지 않는다.
- 요약은 회차 `metadata.summary`. 썸네일은 `imageVariants.*.source`가 있으면 우선 사용한다.
  source가 비어 있으면 유효한 **ripcutId**로 공개 페이지에서 관찰된 다음 이미지 템플릿을 사용한다:
  `https://disney.images.edge.bamgrid.com/ripcut-delivery/v2/variant/disney/{ripcutId}/compose?format=webp&width=720`.
  회차 `_id`와 이미지 `ripcutId`는 다른 값이다. 실제 회차 ripcutId의 HEAD 요청은 HTTP 200/image/webp로
  확인했으나 모든 이미지의 향후 가용성을 보장하지 않는다. 둘 다 없으면 thumbs를 생략한다.
  `_id`나 미확인 imageId로 이미지 URL을 지어내지 않는다. 추가 이미지 확인 요청은 runtime에서 하지 않는다.
- **회차 방영일은 확보하지 못했다.** `originally_available_at`은 생략한다. 작품의 `2025 – 2026` 같은
  연도 범위를 회차 날짜로 만들지 않는다. 작품/시즌 포스터도 이 collector에서는 별도로 채우지 않는다.
- 영화/단편처럼 확인된 시즌·회차 구조가 없는 경우는 미지원이다. 제목 형식 변경, JSON 오류, 불완전
  시즌, HTTP 오류도 `None`과 `DISNEY_PUBLIC reason=UNAVAILABLE_OR_INCOMPLETE` 로그로 안전하게 실패한다.
  일반/테스트 명령은 `ret=fail`로 반환하며 저장하지 않는다. 진단에 raw 응답/예외 내용을 넣지 않는다.
- entity 경로는 공개 builder만 사용하며 실패하면 legacy로 재시도하지 않는다. `/series/.../<code>`와
  옛 코드는 1.0.41부터 새 entity 페이지를 먼저 읽고, 실패하면 기존 legacy provider로 넘어간다. 검색 URL 추출에도 entity를 추가하되
  다른 provider 우선순위는 바꾸지 않는다. 일반 제목 검색 결과 확보 자체는 기존 OTTCODE에 의존한다.
- 요청은 HTML 1회, 연결/읽기 timeout 5초/15초, redirect/재시도/로그인/주기적 polling 없음.
  파싱 입력은 5백만 문자 이하로 제한한다(네트워크 streaming 크기 제한은 아님).

실제 한국어 페이지를 새 parser로 확인한 결과: 시즌 1=6회차, 시즌 2=2회차, 썸네일 URL 8개,
방영일 0개. 이 한 작품의 관찰과 합성 fixture 검증은 live FlaskFarm/모든 Disney 작품의 성공을 뜻하지 않는다.

###### **<쿠팡플레이 공개 provider (1.0.34)>**

쿠팡 코드 입력에 작품 UUID 또는 `https://www.coupangplay.com/content/<uuid>` URL을 넣는다.
`/en/content/<uuid>` 및 기존 `/titles/<uuid>`도 지원한다. URL의 query/fragment와 마지막 `/`는
작품 ID에서 제외한다. 다른 호스트나 잘못된 UUID는 요청하지 않는다. 작품 코드는 `KC<uuid>`다.

- `discover.coupangstreaming.com/v1/discover/titles/{id}`와
  `.../{id}/episodes?season={n}`를 사용한다. 이 adapter는 로그인·계정·쿠키·토큰을 직접 다루지 않는다.
  공개 응답은 서비스가 보장한 외부 개발자 API 계약이 아니며 지역/정책/응답 구조 변화로 실패할 수 있다.
- 작품 `title`, `description` 및 `images.poster.url` (없으면 `story-art.url`)을 사용한다.
  포스터는 `[{url: ...}]`, 회차 썸네일은 해당 회차 `images.story-art.url` 문자열이다.
  작품 포스터를 회차 썸네일로 복제하지 않는다. 별도의 시즌 포스터/제목은 만들어내지 않는다.
- TVSHOW는 정수 `seasons`가 1~30일 때만 수집한다. `seasonList`가 있으면 중복 없이 1~N인지
  교차 검증한다. 각 시즌의 응답 `season`/`episode` 및 제공된 `parent_id`를 검증하며 중복 회차 번호,
  중복 회차 ID, 빈 시즌, 시즌 불일치는 부분 결과까지 폐기한다. 특별 시즌/불연속 시즌은 추정하지 않는다.
  회차 번호는 원본 그대로 사용하고(0 허용), API의 역순 응답은 번호 오름차순으로 정렬한다.
- 마지막에 N+1 시즌을 한 번 확인한다. 구조화된 `SeasonNotFound / DI-7011`(HTTP 400) 또는
  HTTP 200의 빈 배열만 종료로 인정한다. 임의 HTTP 400이나 다른 오류를 정상 종료로 취급하지 않는다.
  상한 도달·선언 개수 불일치·미지원 구조에서는 안전하게 실패한다. 별도의 회차 pagination 계약은
  확인되지 않았으므로, 이 검증이 서비스의 전체 과거 회차 제공을 보장하지는 않는다.
- 회차 `title`은 원본 그대로 수집한다(`1회` 등). 최종 YAML에서만 기존 공통 날짜 제목 규칙을 적용한다.
  날짜는 **해당 회차 `published_at`의 달력 날짜**를 기존 `normalize_date`로 검증해 사용한다.
  이것은 쿠팡의 publication 값이지 모든 작품의 최초 TV 방영일과 동일함을 보장하는 값은 아니다.
  기존 정규화 정책대로 timezone 변환 없이 원래 날짜 부분을 사용한다. 작품 최초일/썸네일 날짜를
  회차에 복제하지 않는다. 결측은 생략하고 잘못된 비어 있지 않은 날짜는 전체 조회 실패로 처리한다.
- 영화(`MOVIE`)는 회차 API를 호출하지 않고 상세 조회 한 번만 사용한다. 기존 YAML 소비 경로와의
  호환을 위해 **합성 시즌 1/회차 1**로 영화 제목·설명을 담는다. 실제 API 회차 번호가 있다는 뜻은 아니다.
  영화의 `published_at` 역시 쿠팡 publication 값이며 최초 극장 개봉일을 추정하지 않는다.
  영화 정보가 없어도 TVSHOW 지원과 무관하며 다른 타입은 미지원으로 반환한다.
- 요청별 연결/읽기 timeout은 5초/15초, 재시도·redirect 추적·주기적 polling은 없다.
  TVSHOW는 상세 1회 + N개 시즌 + 종료 확인 1회(최대 32회), 영화는 1회다.
  timeout은 전체 작업의 절대 wall-clock 제한이 아니므로 느린 응답은 추가 시간이 걸릴 수 있다.
  사용자 요청에 따라 실행되지만 기존 자동 처리 경로에서도 선택될 수 있다. 대량/동시 요청은 피한다.
- `COUPANG`을 기존 사용자 검색 우선순위에 적힌 위치 그대로 다시 포함한다. 다른 provider의 순서는
  바꾸지 않으며 제외를 원하면 우선순위에서 빼면 된다. 제목 검색 자체는 기존 OTTCODE에 의존하며
  새 쿠팡 검색 API를 구현한 것은 아니다. 검색된 쿠팡 작품 실패 시 다음 provider를 새로 검색하는
  기능도 추가하지 않는다. 우선 작품 URL/UUID 직접 조회로 확인하는 것이 좋다.
- `enabled=True`로 기존 공통 명령 gate를 통과한다. 다른 provider용 gate는 제거하지 않는다.
  공개 builder가 실패하면 `None`과 안전한 `COUPANG_PUBLIC reason=...` 로그를 남긴다.
  쿠팡 테스트/일반 생성 명령은 `ret=fail`을 반환하고 저장하지 않는다. 원문 응답/예외 텍스트를
  로그에 넣지 않는다. 미검증 `site_coupang.pyf`의 `make_data`로 재시도하지 않는다.

정책 참고: [웹 robots.txt](https://www.coupangplay.com/robots.txt)의 `/api` 금지는
`www.coupangplay.com` 경로 규칙이며 별도 API 호스트의 허가/금지를 대신 증명하지 않는다.
robots.txt 부재나 적은 요청 횟수도 자동수집 허용 또는 차단 없음의 보장은 아니다.
401/403/429 등에서 즉시 실패하고 우회하거나 반복 재시도하지 않는다.

검증 한계: 합성 fixture 검증과 소수 공개 응답 구조 확인은 실제 FlaskFarm 실행, 모든 작품의
회차 완전성·publication 의미·한국어 가용성 또는 앞으로의 차단 여부를 보장하지 않는다.
기존 한국어 gate, `delete_title`, TMDB 보강, `split_season` 설정은 그대로 적용된다.


######**<날짜 prefix 정책>**

최종 YAML의 회차 제목은 provider와 무관하게 export 경계에서 한 번만 형식을 적용한다.

- 방영일과 제목이 있으면: `2025.05.10.(토) 에피소드 제목`
- 방영일만 있으면: `2025.05.10.(토)` (뒤에 공백 없음)
- 완결이 확인된 시즌의 마지막 회차: `2025.05.10.(토) [마지막회] 에피소드 제목`. 지금은 넷플릭스에만 적용된다.
- 방영일이 없으면: 날짜를 만들지 않고 제목만 출력한다.

날짜는 최종 `originally_available_at` 값만 사용하고 기존 한국어 한 글자 요일 관례를 유지한다.
제목의 날짜 표시는 `support_site`의 Daum 회차 제목과 같은 `YYYY.MM.DD.(요일)`이다(예: `2026.02.10.(화)`). 1.0.31~1.0.39는 `2026.2.10(화)`로 출력했다.
작품/시즌 제목에는 이 날짜 장식을 적용하지 않는다. 날짜를 확인하지 못한 회차에는 날짜를 지어내지 않는다.
Wavve/Tving/Prime/AppleTV/EBS의 중간 provider 데이터에서는 날짜 장식을 만들지 않는다.
따라서 코드 테스트 화면의 원본 메타데이터와 최종 YAML의 표시 제목은 다를 수 있다.

선두 날짜+요일 장식은 월/일 1~2자리를 모두 인식한다. 새 `YYYY.MM.DD.(요일)` 및 과거의 `YYYY.M.D(요일)`/`YYYY.MM.DD(요일)`/`YYYY-MM-DD(요일)` 장식도 제거 후 현재 날짜로 다시 붙인다.
반복 접두어도 제거하며 제목 안의 일반 숫자/날짜(요일 없는 날짜 포함)는 보존한다.
이 제한된 구문이 실제 제목 자체와 우연히 동일한 경우는 provenance 정보 없이 구별할 수 없다.
한국어 판정도 같은 장식을 제거한 제목과 원래 요약으로 수행한다. 요일만 한국어라고 생성 허용하지 않는다.
기존 마지막 회차 기반 한국어 판정 범위는 유지한다. 제목이 없어도 한국어 요약이 있으면 날짜만인 제목으로 출력 가능하다.

티빙은 provider가 반환한 방영일을 유지한다.
썸네일 URL의 `/YYYYMMDD/`는 방영일 근거가 아니므로 더 이상 날짜 fallback으로 사용하지 않는다.
이 변경은 기존에 저장된 YAML이나 레거시 provider가 이미 반환한 날짜의 출처를 소급 교정하지 않는다.

###### **<티빙 E코드 입력 및 TMDB 값 보존 (1.0.36)>**

티빙 회차 코드(`E...`) 직접 입력도 날짜 보강 전 부모 프로그램 코드(`P...`)로 연결한다.
기존 legacy metadata 조회에는 원래 E코드를 그대로 전달하여 회차 선택/수집 동작을 바꾸지 않는다.
그 뒤 `https://www.tving.com/contents/{E코드}` 공개 HTML을 한 번 읽어 `__NEXT_DATA__`의
`props.pageProps.contentInfo.code`가 요청한 E코드인지, `program_code`가 P코드인지 확인한다.
별도로 `pageProps.programCode`가 있다면 두 프로그램 ID도 일치해야 한다.

- 기존 show.code가 요청 E코드(또는 그 KV 접두어형), 확인된 P코드, 빈 값/누락인 경우에만
  복사본의 show.code를 `KV+P코드`로 정규화한다. E코드를 그대로 남기면 기존 program-match guard가
  올바르게 변환된 P코드마저 거부하므로 이 연결도 함께 필요하다. 다른 프로그램/회차 코드는 덮어쓰지 않는다.
- 기존 `enrich_tving_dates`에는 확인된 P코드와 복사본을 전달한다. 기존 제목/요약/회차 구조/유효한 날짜,
  code-first 매칭, season1-only frequency fallback, 페이지 상한은 그대로 유지한다.
- 공개 조회 실패·잘못된 HTML/JSON·응답 identity 불일치·로컬 코드 충돌이면 **추가 날짜 보강만 생략**하고
  기존 metadata로 진행한다. 코드 충돌을 임의로 교정하거나 E코드로 프로그램 API를 다시 요청하지 않는다.
- 단일 시즌 P코드 입력은 추가 공개 HTTP 요청 없이 기존 경로 그대로다(다중 시즌은 아래 1.0.39 규칙).
  E 조회는 연결/읽기 timeout 5초/15초,
  redirect/재시도/polling 없음, 최소 User-Agent만 사용한다. 로그인 정보·세션·쿠키를 직접 읽거나 저장하지 않는다.
  파싱 HTML은 5백만 문자 이하로 제한한다(네트워크 streaming/전체 wall-clock 제한은 아님).
- 로그는 `TVING_INPUT_DIAG reason=EPISODE_RESOLVED`, `EPISODE_RESOLUTION_FAILED`,
  `LOCAL_PROGRAM_CONFLICT` 중 하나다. raw HTML/응답/예외 텍스트는 출력하지 않는다.
  E 변환 실패로 보강을 건너뛰면 그 호출에는 `TVING_DATE_DIAG`가 없을 수 있으므로 두 로그를 함께 본다.
- 공개 페이지의 `episode_broad_dt` 직접 주입은 이번에는 추가하지 않는다. 페이지에는 진입 회차 하나만
  있으며, legacy 결과의 여러 회차에 이를 복제하면 안 된다. 특히 회차 code가 없는 결과의 별도 매칭을
  안전하게 설계하기 전에는 기존 support_site 회차별 날짜 경로를 유지한다.

TMDB 보강의 episode 날짜/썸네일은 새 값이 기존 공통 `normalize_date` / `normalize_thumb`로
정규화되고 비어 있지 않은 경우에만 기존 값을 갱신한다. 필드 조회 예외, `None`, 빈 값 또는 지원하지 않는
형식이면 원래 episode 값을 보존한다. 원래 키도 없었다면 빈 값을 유지하며 최종 export에서 생략한다.
유효한 새 TMDB 값이 있으면 기존 TMDB 우선 정책은 유지한다. 날짜와 썸네일의 성공/실패는 독립적으로 처리한다.
썸네일 검증은 데이터 형식 검사이며 이미지 URL의 실제 접속 성공을 보장하지 않는다.
이 변경은 episode 두 필드만 대상으로 하며, TMDB 작품/시즌 전체 조회 실패 처리, 다른 metadata 필드,
기존 in-place merge 계약은 변경하지 않는다. 이미 저장된 YAML을 소급 수정하지도 않는다.

검증은 stub API/합성 fixture 기준이다. 실제 사용자 환경에서 E→P 변환 이후 해당 작품의
support_site 프로그램/회차 API가 정상 응답하는지는 새 로그로 별도 확인해야 한다.

###### **<티빙 실제 회차 방영일 보강>**

티빙 legacy 조회/기존 제목 정리 후, 날짜가 비어 있는 회차만 `support_site.SupportTving`의
`get_program_programid` / `get_frequency_programid` raw 응답으로 선택적으로 보강한다.
`support_site`는 이미 `info.yaml`에 선언된 필수 플러그인이며, 이 보강은 별도 설정 스위치 없이
가능한 경우에만 적용된다. `metadata` 플러그인을 새 의존성으로 추가하지 않는다.

- 요청한 프로그램 ID와 응답 프로그램 `code`를 확인한다. 기존 작품 코드가 다른 경우 보강하지 않는다.
- 회차 `code`(raw 또는 `KV` 접두어)가 있으면 유일한 코드 일치만 사용한다. 코드가 불일치하면 회차번호로 재시도하지 않는다.
- raw API에서 시즌 번호 필드는 확인되지 않았다. 공개 페이지로 범위를 확인하지 않은 경우,
  코드 없는 회차는 **작품 코드가 프로그램과 일치하고,
  로컬 시즌이 하나뿐이며 그 index가 1인 경우에만** `(시즌 1, frequency)`로 매칭한다.
  이는 프로그램별 단일 시즌 표현을 사용하는 제한적인 매핑 관례이지 원격 시즌 번호를 확인했다는 뜻은 아니다.
  다중 시즌·특집 시즌(0)·그 밖의 시즌 번호에서는 코드 없이 날짜를 추정하지 않는다.
  아래 공개 P코드 페이지로 확인·필터링한 시즌만 예외로 해당 시즌 번호의 frequency 매칭을 허용한다.
- source/target의 중복 코드·중복 회차번호 또는 같은 source를 여러 target이 요구하면 모호한 매칭은 건너뛴다.
- 채택하는 날짜는 회차 `episode.broadcast_date`뿐이다. 8자리 `YYYYMMDD`는 `YYYY-MM-DD`로 변환 후
  기존 export 날짜 검증을 통과해야 한다. 프로그램 `broad_dt`나 이미지 URL의 날짜는 사용하지 않는다.
- 기존의 유효한 날짜, 제목, 요약, 이미지와 시즌/회차 구조는 보존한다. 비어 있지 않은 잘못된 기존 날짜도
  임의로 고치지 않으며 기존 export 검증 정책을 따른다. 새 회차를 추가하는 기능은 아니다.
- 최대 10페이지까지만 요청한다. 정상 종료(`has_more=N`)까지 수집한 결과만 적용한다.
  호출 예외·인증 오류 응답·잘못된 응답 구조·반복 페이지·빈 중간 페이지·상한 도달 시 부분 보강도 취소하고
  원래 데이터를 유지한다. 명시적인 마지막 빈 페이지(`has_more=N`)는 정상 종료로 취급한다.
- adapter 내부의 import/호출 실패는 원래 데이터로 fallback한다. 필수 플러그인 자체가 없을 때의
  FlaskFarm 전체 로딩까지 복구하는 기능은 아니다. 인증 상태는 `support_site`에 맡기며 이 adapter는
  비밀번호·쿠키·토큰을 직접 조회/저장하거나 API 응답·예외 내용을 로깅하지 않는다.

오프라인 fixture 검증은 실제 계정 인증이나 날짜/회차 수의 완전성을 증명하지 않는다.
외부 메서드의 timeout·토큰 갱신·호출 제한은 `support_site` 구현에 의존한다. 페이지 상한은 개별 요청의
실행 시간 제한이 아니므로 live FlaskFarm에서 응답 시간과 실제 매칭률은 별도 확인이 필요하다.

###### **<입력한 티빙 P코드의 시즌만 출력 (1.0.39)>**

legacy가 여러 시즌을 묶어 반환한 **P코드 직접 입력**에만 적용한다. 공개
`https://www.tving.com/contents/{P코드}` HTML을 1회 조회하여 `contentInfo.program_code`가
요청 P코드와 일치하는지 확인하고, `season_no`와 같은 로컬 `index`가 유일할 때만 복사본에 남긴다.
예를 들어 `season_no=4`가 확인되면 시즌 4만 출력하며 원래 index/제목/포스터/회차 번호를 보존한다.
회차 개수는 시즌 식별에 사용하지 않는다. API가 일부 회차만 제공하더라도 다른 시즌을 선택하지 않는다.

- `season_no`는 양의 정수 또는 숫자 문자열만 인정한다. 시즌 0/누락/비정상 값,
  로컬 일치 0개 또는 중복 index(예: 정규 시즌 3과 스페셜 시즌 3)는 필터링하지 않는다.
- 공개 페이지 실패/identity 충돌도 필터링하지 않고 기존 다중 시즌 code-first 보강을 유지한다.
  단일 시즌과 E코드 입력의 기존 선택·매칭 규칙 및 요청 수는 변경하지 않는다.
- 이미 날짜가 모두 있어도 시즌 필터링은 적용한다. 확인된 시즌에만 기존 support_site 날짜 보강을 실행하며,
  code-first, 중복 source/target 차단, 기존 날짜 우선, 전량 fetch 폐기 정책은 유지한다.
  공개 페이지의 진입 회차 날짜를 다른 회차에 복제하지 않는다.
- 공개 identity로 필터링이 성공했다면 날짜 API 실패와 관계없이 **그 시즌만 유지**한다.
  날짜가 없는 회차는 export에서 날짜 필드를 생략한다. 이 경우에도 다른 시즌을 다시 붙이지 않는다.
- 필터링된 결과에만 `split_season` 복제를 생략한다. 미필터링/다른 provider의 설정 동작은 그대로다.
  선택 상태는 함수 인자/로컬 변수로만 전달하며 YAML에 내부 표식을 넣지 않는다.
- 공개 조회는 E코드 처리와 같은 연결/읽기 timeout 5초/15초, redirect·재시도 없음,
  최소 User-Agent 및 HTML 파싱 크기 제한을 사용한다. live 응답/계정 검증은 오프라인 테스트와 별개다.
- `TVING_INPUT_DIAG`의 `SCOPE_SELECTED`, `SCOPE_NO_MATCH`, `SCOPE_AMBIGUOUS`,
  `SCOPE_PROGRAM_MISMATCH`, `SCOPE_LOCAL_PROGRAM_CONFLICT`, `SCOPE_SEASON_INVALID`,
  `SCOPE_INVALID_LOCAL_SHAPE`, `SCOPE_LOOKUP_FAILED`로 선택/포기 이유를 구분한다.
  선택 후 `TVING_DATE_DIAG.scope_reason=VERIFIED_PROGRAM_SEASON`은 그 범위의 날짜 매칭을 뜻한다.

**진단 로그 (1.0.33부터)**

새 버전이 실제 로드된 환경에서 티빙 테스트를 한 번 실행한 뒤, make_yaml의 **로그** 메뉴에서
`TVING_DATE_DIAG`를 찾는다. adapter 호출이 반환될 때 INFO 수준 JSON 한 줄을 남긴다.
INFO 로그가 필터링되거나 adapter 호출 전에 실패한 경우에는 표시되지 않을 수 있다.
로그는 YAML/테스트 결과 JSON에 추가되지 않으며, 날짜 보강 판단·페이지 상한·매칭 규칙도 바꾸지 않는다.

- `reason`: 호출의 최종 결과. `APPLIED`이면 `applied`가 실제 추가한 날짜 개수다.
  `NO_UPDATES`일 때 상세한 건너뛴 이유는 `reason_counts`에 있다.
- `PAGE_CAP_REACHED_DISCARD`: 페이지 10에서도 종료되지 않아 전량 폐기.
  `pages`에는 각 페이지의 번호·행수·검증된 `has_more`만 기록한다.
  빈 중간/반복 페이지는 각각 `EMPTY_PAGE_DISCARD` / `REPEATED_PAGE_DISCARD`다.
- `frequency_scope` / `scope_reason`: API 조회 전 로컬 시즌 구조에서 계산한 회차번호 매칭 가능 여부.
  `NO_SEASON1_SCOPE` / `MULTI_SEASON_SKIPPED`는 **코드 없는 회차의 fallback 제약**이며 코드 매칭까지 금지하지 않는다.
  페이지 상한에 걸려 매칭을 시작하지 못해도 시즌 제약을 함께 확인할 수 있다.
- `local_program_match`와 `program_match`: 로컬/응답 프로그램 코드 일치 여부. 응답 확인 전에는 `program_match=null`.
  `NO_PROGRAM_MATCH`는 응답 코드 검증 실패이지 로그인 실패를 확정하는 메시지가 아니다.
- `season_count`, `seasons`: 보강 전 시즌 수와 위치/숫자 index. 최대 20개만 표시하고 잘리면 `seasons_truncated=true`.
  결측은 `MISSING`, 안전하게 숫자로 표시할 수 없는 값은 `UNREPRESENTED`로 표기하며 원문은 출력하지 않는다.
- `matching_started`, `code_attempts`, `frequency_attempts`, `unique_candidates`: 실제 매칭 단계 진입과 시도/유일 후보 수.
  기존 날짜가 있는 회차도 중복 소유권 검사를 위해 포함한다. 매칭 전에 실패하면 시도 수 0은 정상이다.
  `CODE_MISMATCH`, `NO_CANDIDATE`, `AMBIGUOUS_*`, `DUPLICATE_TARGET`, `SOURCE_REUSED`는 상세 매칭 제약이다.
- `source_date_valid/missing/invalid`: 읽은 raw 회차 날짜의 파싱 결과 수(후에 폐기된 페이지도 포함).
  `DATE_INVALID` / `DATE_MISSING`은 source 날짜 상태, `MATCHED_DATE_UNAVAILABLE`은 매칭 후보의 날짜가 없다는 뜻이다.
  이유별 집계는 서로 배타적이지 않으며, 다른 회차의 문제일 수도 있으므로 `applied`와 함께 해석한다.
- `SUPPORT_SITE_UNAVAILABLE`: import/클래스 접근 실패. `PROGRAM_API_ERROR` / `PAGE_API_ERROR`는 해당 호출 단계의 예외
  (메서드 부재 포함)이며 인증·네트워크 중 무엇이 원인인지는 이 코드만으로 확정하지 않는다.
  `stage`와 `page`는 마지막 도달 위치다. 응답을 못 받은 페이지는 `rows=null, has_more=UNAVAILABLE`로 남는다.
- `INVALID_LOCAL_SHAPE`, `INVALID_PROGRAM_ID`, `LOCAL_PROGRAM_MISMATCH`, `NO_MISSING_DATES`, `NO_SOURCE_ROWS`는
  입력/수집 상태에 따른 조기 종료다. `NO_MISSING_DATES`에는 수정하지 않는 잘못된 기존 비어 있지 않은 날짜도 포함된다.
  잘못된 프로그램/페이지 응답은 `PROGRAM_RESPONSE_INVALID` / `PAGE_RESPONSE_INVALID` /
  `PAGE_RESULT_INVALID` / `PAGE_EPISODE_INVALID`, 그 밖의 처리 예외는 `ENRICHMENT_ERROR`로 구분한다.

로그에 작품/회차 코드, 제목, URL, 실제 날짜 값, 토큰·쿠키·헤더, raw 응답 또는 예외 텍스트를 넣지 않는다.
같은 시각의 다른 요청과 혼동하지 않도록 문제 작품을 한 번씩 재현하고 해당 시각의 한 줄을 확인한다.
logger/진단 처리 실패도 기존 결과를 바꾸지 않는다. 외부 메서드가 반환하지 않는 경우에는 완료 로그도 없으며,
다른 플러그인의 자체 로깅까지 이 adapter가 통제하지는 않는다.

이전 시즌 목록 API 탐색은 종료했다. `api_get`/`get_recent_program_codes`를 호출하던 임시 진단
모듈과 background hook은 제거했으며 새 기능에서 재시도하지 않는다.

###### **<YAML 출력 정규화>**

TMDB 보강이 끝난 뒤, 파일 저장 직전에 입력 데이터의 복사본을 정규화한다.

- 존재하는 키의 우선순위:
  - 작품: `primary, code, title, posters, seasons`
  - 시즌: `index, posters, title, episodes`
  - 회차: `index, title, summary, thumbs, originally_available_at`
- 기존 `summary`, `extras`, 배우 등의 확장 필드는 core 키 뒤에 보존한다. 회차의 내부 `code` 제거는 기존 정책을 유지한다.
- `title`과 `summary`는 literal block으로 출력한다(일반적으로 `|-`, 빈 문자열은 `''`).
- `posters`: URL 문자열/문자열 목록을 `[{url: URL}]`로 변환한다. 기존 URL 딕셔너리의 부가 정보는 보존한다.
- `thumbs`: 문자열 URL을 사용한다. 목록은 원래 순서에서 첫 번째 사용 가능한 URL을 선택한다.
  이미지 객체는 `url`, 그다음 TMDB art의 `value` 문자열을 사용한다. 작품 포스터로 회차/시즌 이미지를 새로 채우지는 않는다.
- 이미지·날짜가 없으면 생략한다. 이미 존재하는 빈 `posters`는 `[]`로 출력할 수 있다.
- 날짜는 실제 달력상 유효한 `YYYY-MM-DD` 문자열로 출력한다. 입력은 명확한 `YYYY.MM.DD`도 허용한다.
  명시적인 ISO datetime/date 값은 그 값의 날짜 부분을 사용하며 timezone을 변환하지 않는다.
  임의 날짜 문구, 월/일 순서가 모호한 입력, epoch 숫자, URL에서 날짜를 추정하지 않는다.
  알 수 없는 **비어 있지 않은** 이미지 구조나 잘못된 날짜는 임의 변환/삭제하지 않고 `ValueError`로 저장을 중단한다.
  정규화와 직렬화는 대상 파일을 열기 전에 수행한다.
  일반 생성 명령은 이 `ValueError`를 잡아 `ret=fail`과 데이터 형식 오류 안내를 반환한다.
  자동 처리 루프는 기존 항목별 예외 처리/건너뛰기 정책을 유지한다. 다른 모든 오류를 복구하는 기능은 아니다.
- Netflix/Prime/EBS의 누락된 작품 코드는 기존 입력 ID 추출 후 각각 `FN`/`FP`/`KE`를 붙인다.
  AppleTV의 기존 raw ID에는 `FA`를 붙이며 이미 접두어가 있으면 중복 추가하지 않는다.
  다른 provider의 기존 코드 및 Netflix/Prime/EBS가 반환한 비어 있지 않은 코드는 유지한다.
- **기존 설정 우선:** `is_primary=false`이고 `delete_title=true`이면 최상위 제목을 계속 생략한다.
  예시처럼 최상위 제목을 출력하려면 `delete_title`을 끈다. 원본 입력의 제목은 삭제하지 않는다.
- `primary` 의미, 시즌/회차 번호, provider fallback 순서는 변경하지 않는다.
  날짜가 있고 회차 제목이 없을 때 날짜 표시 제목만 추가하며, 제목 내용/시즌/회차를 지어내지는 않는다.
  이 어댑터는 수집 완전성을 보증하는 전체 schema validator가 아니다.
  저장 경로/파일명 정책과 기존 `split_season`의 시즌 메타데이터 손실 문제는 이번 변경 범위에 포함하지 않는다.

###### **<오프라인 검증>**

이번 변경에서 추가한 집중 검증은 다음과 같이 실행한다.

```sh
python3 -B -m unittest discover -s tests -v
```

`tests/test_export_boundary.py`는 합성 fixture로 정규화, 제목 삭제 설정, 코드 주입, 티빙 날짜 처리와 기존 fallback 순서를 검사한다.
쿠팡 builder는 네트워크 함수를 주입해 단일/다중 시즌, 영화, 오류·종료조건·번호·날짜·URL 및 dispatch를 검증한다.
회차 제목의 날짜/제목 결측 조합, 재정규화, 한국어 판정, 생성 명령의 validation 실패 응답도 격리 검증한다.
Writer는 setup stub으로 import하고 provider 함수는 실제 소스 AST에서 격리해 실행한다.
실제 OTT 응답, 계정, `.pyf`, FlaskFarm 또는 외부 YAML 소비자의 통합 검증을 대체하지 않는다.
