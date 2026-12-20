# 스레드(Threads) 카드뉴스 실습

## 1. 먼저 게시 없이 확인하기

ZIP을 풀어 `threads-card-carousel` 폴더를 OpenClaw 작업 폴더의 `skills` 아래에 넣고 새 대화를 연다. `skills/threads-card-carousel/SKILL.md`가 보이면 된다. Python 3.10 이상, 표준 라이브러리만 필요하다. 아래 명령은 스킬 폴더에서 실행한다. `python` 대신 Windows는 `py -3`, macOS·Linux는 `python3`도 가능하다. `cards`는 실제 결과 폴더의 절대 경로로 바꾼다.

> 보리로 만든 cards 폴더를 쓰레드용으로 점검해 줘. 전송하거나 게시하지 마.

```text
python -X utf8 -B scripts/selftest.py
python -X utf8 -B scripts/carousel.py "cards" --offline
```

`cards/jpeg/01.jpg`부터 순서대로 2~20장, 각 10 MB 미만의 서로 다른 JPEG와 `cards/threads.txt`(UTF-8)를 준비한다. 보리의 기본 원고는 여섯 장을 한 글로 올린다. **2장씩 세 글**로 나누려면 아래처럼 본문 사이에 `---`를 한 줄씩 넣는다. 각 글은 1~500자다. 이미지가 나누어떨어지지 않으면 앞 글부터 한 장씩 더 들어간다. 각 글에 적어도 두 장이 필요하다.

```text
한빛부품의 가상 시세를 놓고 두 사람이 다른 판단을 했습니다. (1/3)
---
두 사람이 주목한 숫자는 각각 무엇일까요? (2/3)
---
이번 예제는 수업용 가상 자료입니다. 여러분이라면 어떤 정보를 더 확인하시겠어요? (3/3)
```

## 2. 처음 한 번 계정 연결

1. [Meta 앱](https://developers.facebook.com/apps/)에서 Threads API 사용 사례를 열고 본인 Threads 계정으로 승인한다. 개발 모드라면 앱의 테스터 초대를 본인 Threads 설정에서 수락한다. `threads_basic` 및 `threads_content_publish` 권한을 확인하고 **Threads 사용자 액세스 토큰**을 발급받는다. Instagram·Facebook 토큰이나 앱 시크릿과 혼동하지 않는다. [공식 문서](https://developers.facebook.com/docs/threads/)
2. 본인의 비공개 터미널에서 `사용자명`을 실제 Threads 핸들로 바꾼다. 토큰은 명령에 쓰지 않고, 숨김 입력창에만 붙여 넣는다. 계정 조회 결과가 일치하면 `configured`가 표시된다.

```text
python -X utf8 -B scripts/carousel.py --setup 사용자명
```

Windows는 `%LOCALAPPDATA%\ThreadsToolkit`, 그 외는 `~/.config/ThreadsToolkit`에 `account.json`과 로컬 평문 `.env`를 둔다. 기존 `THREADS_ACCESS_TOKEN` 환경 변수 또는 `.env`를 먼저 사용하고 기존 파일은 덮어쓰지 않는다. 개인 전용 폴더에서만 사용한다. 비밀 관리자로 `THREADS_ACCESS_TOKEN`, `THREADS_USERNAME`, 필요 시 `THREADS_USER_ID`를 실행 환경에 제공해도 된다. 토큰과 `carousel-jobs` 작업 기록은 공유하지 않는다. 만료 시 기존 저장소에서 교체한다. 토큰 갱신은 [참고 문서](api-notes.md)를 참조한다.

## 3. 사진을 전달할 방법 선택

Threads는 Meta 서버가 읽을 수 있는 이미지 URL이 필요하다. Instagram의 영상 직접 전송과 다르다. 아래 **한 가지** 방식만 선택한다.

- 이미 공개한 사진: 같은 사진의 HTTPS 직접 주소를 `01.jpg` 순서대로 한 줄에 하나씩 `urls.txt`에 넣는다. 로그인·쿠키가 필요한 주소와 미리보기 페이지는 사용할 수 없다. 게시되는 것은 URL의 이미지다. 로컬 파일과 동일한지 사용자가 확인한다.
- 공개할 수 있는 로컬 사진: `--allow-tmpfiles`는 JPEG를 **외부 서비스 tmpfiles.org에 임시 공개**하는 명시적 선택이다. 링크를 아는 누구나 열 수 있으므로 개인·회사·학생 자료에는 사용하지 않는다. 보관 시간과 삭제는 보장할 수 없다. 서비스가 중단되거나 서명 링크가 달라지면 실행이 중단된다.

## 4. 실제 게시와 복구

첫 줄은 계정과 파일만 확인한다. 아래 두 게시 예시는 **둘 중 하나만** 본인 계정에서 실행한다. 게시에 동의한 경우에만 사용한다.

```text
python -X utf8 -B scripts/carousel.py "cards" --account 사용자명
```

**기존 공개 URL 사용:**
```text
python -X utf8 -B scripts/carousel.py "cards" --account 사용자명 --publish --urls "urls.txt"
```

**외부 임시 공개에 동의한 경우:**
```text
python -X utf8 -B scripts/carousel.py "cards" --account 사용자명 --publish --allow-tmpfiles
```

글별 `verified_part`에 링크와 사진 수가 표시된다. `verified`는 전체 확인, `already_verified`는 기존 게시물이다. API가 처리한 이미지 개수와 링크를 확인하며 원격 사진의 바이트까지 대조하지 않는다. 같은 기기의 계정·이미지 순서별로 작업을 기록한다. 다른 PC와 기록을 공유하지 않으므로 동시에 실행하지 않는다. 최근 글 25개 중 같은 원고도 보수적으로 중단한다.

오류가 나면 원고를 변경하거나 기록을 지우기 전에 `python -X utf8 -B scripts/carousel.py "cards" --status`로 확인한다. `publish_pending`이면 게시 요청 결과가 불확실하다. 부모 상태·후보 ID와 실제 계정을 대조하고 재게시하지 않는다. `published_id_known` 뒤 검증 실패는 게시가 확인된 상태다. 처리 중단이 게시 요청 전이고 계정·사진·동의가 여전히 같을 때만 같은 명령으로 이어간다. `EXPIRED`나 `ERROR`는 게시 여부와 링크 만료를 확인한 뒤 처리한다.
