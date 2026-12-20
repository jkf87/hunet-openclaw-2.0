# Instagram 영상 캐러셀 | 설치와 사용

## 처음 한 번

1. ZIP 또는 `.skill`(ZIP 형식) 안의 `instagram-graph-video-carousel` 폴더를 본인 OpenClaw 워크스페이스의 `skills` 안에 푼다. 기본 예: `~/.openclaw/workspace/skills/instagram-graph-video-carousel/SKILL.md`. 한 단계 더 중첩되지 않도록 한다. 새 대화에서 스킬 이름을 불러 확인한다. 이미 같은 스킬이 있으면 중복 설치하지 않는다.
2. Python 3.10 이상이 필요하다. 추가 설치 패키지는 없다. 아래 명령은 SKILL.md가 있는 폴더를 기준으로 한다. Windows에서 `python` 대신 `py -3`, macOS/Linux에서는 `python3`도 가능하다. `python -X utf8 -B scripts/selftest.py`는 테스트용 가짜 API만 사용한다.
3. [Meta 앱](https://developers.facebook.com/apps/)에서 **Instagram API with Facebook Login**을 사용한다. Facebook 페이지에 연결된 Instagram 프로페셔널 계정(비즈니스/크리에이터)과 해당 페이지를 관리할 권한이 필요하다. 앱에 `instagram_basic`, `instagram_content_publish`, 필요한 페이지 권한(예: `pages_read_engagement`, 페이지 목록 조회 시 `pages_show_list`)을 부여한다. 개발 모드에서는 앱 역할과 테스트 계정 연결을, 다른 사용자를 받는 앱은 앱 검수·접근 수준을 확인한다. [공식 시작 안내](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/) · [콘텐츠 게시](https://developers.facebook.com/docs/instagram-platform/content-publishing/)
4. [Graph API Explorer](https://developers.facebook.com/tools/explorer/)에서 본인 앱과 Facebook 사용자 토큰으로 `GET /me/accounts?fields=name,instagram_business_account{id,username}`를 조회한다. 대상 페이지의 **instagram_business_account.id**와 **username**을 고른다. 페이지 ID, 앱 ID, Facebook 사용자 ID와 다르다. 앱 시크릿이나 Threads 토큰은 쓰지 않는다. Instagram Login 전용 토큰은 이 도구의 대상이 아니다.
5. 본인 PC의 비공개 터미널에서 아래 자리표시자를 실제 숫자 ID와 사용자명으로 바꿔 실행한다. **토큰은 명령에 붙이지 않는다.** 화면에 표시되지 않는 입력창에서만 입력한다. 채팅으로 보내지 않는다. `configured`와 계정·한도를 확인한다. 이 과정은 Meta에 게시하지 않는다.

```text
python -X utf8 -B scripts/carousel.py --setup IG숫자ID 사용자명
```

기본 저장 폴더는 Windows `%LOCALAPPDATA%\InstagramToolkit`, 그 외 `~/.config/InstagramToolkit`이다. `account.json`은 ID·계정명, `.env`는 로컬 평문 `INSTAGRAM_ACCESS_TOKEN`이다. 사용자 전용 디렉터리에서만 사용하고 동기화·공유하지 않는다. 기존 `.env` 또는 환경 토큰이 있으면 재사용하고 덮어쓰지 않는다. 토큰 만료 시 기존 저장소에서 교체한다. 영구 저장을 피하려면 비밀 관리자로 `INSTAGRAM_ACCESS_TOKEN`을 실행 환경에 주입한다. `INSTAGRAM_USER_ID`와 `INSTAGRAM_USERNAME`도 함께 환경에서 제공하면 설정 파일 없이 동작한다. 서로 다른 사용자·PC가 작업 기록을 공유하지 않으므로 같은 게시물을 여러 PC에서 동시에 실행하지 않는다. 설정 파일을 원고 폴더에 넣지 않는다.

## 매번 사용

```text
cards/
  instagram.txt        UTF-8, 게시할 최종 원고 1~2,200자
  instagram/
    01.mp4
    02.mp4
    03.mp4
```

2~10개를 1부터 연속 번호로 준비한다. `01-표지.mp4`처럼 번호 뒤 구분자 사용 가능. 같은 내용의 중복 영상은 제외한다. `instagram` 하위 폴더가 없으면 지정 폴더의 MP4를 읽는다. `--caption "다른원고.txt"`로 명시적으로 바꿀 수 있다. 파일별 100 MB 이하, 같은 비율의 MP4(H.264, 오디오 사용 시 AAC 권장)를 준비한다. 로컬 검사는 파일 구조와 크기를 검사할 뿐 코덱·길이·화면 잘림을 보장하지 않는다. 최종 수용 여부는 Meta 처리 결과를 따른다.

- **대화 예:** “이 cards 폴더를 인스타 API로 점검만 해줘.” / “이 cards 폴더를 @내계정 인스타에 영상 캐러셀 하나로 게시해 줘.” 경로나 첨부 폴더를 함께 제공한다.
- **파일만:** `python -X utf8 -B scripts/carousel.py "cards" --offline`
- **계정·한도·최근 글까지 점검:** `python -X utf8 -B scripts/carousel.py "cards"` (업로드 없음)
- **실게시:** `python -X utf8 -B scripts/carousel.py "cards" --account 사용자명 --publish` (점검 포함, 별도 명령 불필요)
- **중단 후 조회:** `python -X utf8 -B scripts/carousel.py "cards" --status` (게시 없음)

## 실제 게시에서 확인한 동작과 복구 원칙

- 로그인 방식에 맞는 `graph.facebook.com`을 사용한다. 다른 도메인의 인증 실패만으로 토큰을 폐기하지 않는다. 직접 업로드가 확인된 기본 버전은 `v22.0`이다. 버전 지원 종료 시 Meta의 지원 버전을 확인하여 `INSTAGRAM_GRAPH_VERSION`을 `v숫자.숫자` 형식으로 설정하고 점검부터 한다. HTTP 400/403에서 Meta 코드 190은 토큰 만료·유효성, 10/200은 권한·앱 역할·페이지 연결을 먼저 확인한다. 429는 대기 후 조회한다. 한도 조회 성공만으로 게시 권한 전체가 보장되지는 않는다.
- `VIDEO` + `is_carousel_item=true` + `upload_type=resumable`로 만든 첫 컨테이너에 바로 전송한다. 별도 테스트 게시나 외부 공개 URL이 필요 없다. 첫 영상 처리가 끝나야 나머지를 보내며, 모든 영상과 부모가 `FINISHED`일 때만 게시한다. 검증은 게시 ID·캡션·캐러셀 유형·영상 개수·링크 기준이다. 파일 순서는 요청 단계에서 보장하며 게시 후 원본 바이트까지 대조하지는 않는다.
- 계정과 **순서가 같은 영상 내용**을 기준으로 `carousel-jobs`에 상태를 저장한다. 같은 PC에서 폴더 이름만 바꿔도 동일 작업이다. 최근 25개의 동일 캡션은 오탐 가능성이 있어 후보로만 표시하고 중단한다. `same_videos_different_caption`이면 이전 게시부터 확인한다. 같은 글을 다시 올리려고 기록을 지우지 않는다.
- `processing_timeout` 등은 `--status`로 확인한다. 게시 요청 전이고 기록된 컨테이너가 정상 처리됐다면 원래 게시 승인이 유효한 범위에서만 같은 `--publish`로 이어간다. 응답이 없던 업로드는 재전송하지 않고 상태부터 확인한다. `ERROR`/`EXPIRED`는 원인을 검토한다. 새 컨테이너가 필요하면 기존 게시 여부와 원본을 먼저 점검한다.
- `publish_pending`은 게시 결과가 불명확한 상태다. `--status`로 부모와 최근 캡션 후보를 확인하고 실제 계정에서 대조한다. 자동 재발행하지 않는다. `published_id_known` 뒤 검증 실패는 **게시됨·검증 미완료**다. 같은 명령의 `--status`로 재검증한다. `already_verified`는 기존 게시물이다. 실행 결과는 JSON 줄 단위, 성공 시 종료 코드 0, 중단 시 0 이외다.
