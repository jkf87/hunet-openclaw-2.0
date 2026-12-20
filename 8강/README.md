# 8강 · 브리핑을 스레드·인스타 게시물로 만들어 올리기

브리핑 한 편으로 카드 6장을 만든 뒤, 같은 `cards` 폴더로 스레드와 인스타그램에 각각 게시해 봅니다. **첫 실습은 계정이나 토큰 없이** 제작과 점검까지만 진행하세요.

| 단계 | 내려받기 | 준비물과 결과 |
|---|---|---|
| ① 제작 | [보리와 파랑이 ZIP](https://github.com/jkf87/hunet-openclaw-2.0/releases/download/lesson-08-v1.0.0/bori-brief.zip) · [스킬](./bori-brief/SKILL.md) | Node.js 22+ · 카드, 원고, 쇼츠 |
| ② 스레드(쓰레드) | [Threads ZIP](./downloads/threads-card-carousel.zip?raw=1) · [설정 안내](./threads-card-carousel/references/guide.md) | Python 3.10+ · JPEG 캐러셀 한 글 또는 연속 답글 |
| ③ 인스타그램 | [Instagram ZIP](./downloads/instagram-graph-video-carousel.zip?raw=1) · [설정 안내](./instagram-graph-video-carousel/references/guide.md) | Python 3.10+ · MP4 영상 캐러셀 한 게시물 |

필요한 ZIP만 받아도 됩니다. 이미 보리 스킬을 설치했다면 ②·③만 추가하세요. [게시 실습 바로 가기](#publish)

먼저 ① ZIP을 오픈클로에 첨부하고 아래 한 줄을 보내세요.

> 이 스킬을 작업 폴더에 설치하고 보리로 8강 예제 만들어 줘.

![한빛부품 가상 시세를 다룬 보리와 파랑이의 움직이는 카드 여섯 장](./preview.gif)

## 설치한 뒤에는 한 줄로 요청하세요

| 하고 싶은 일 | 오픈클로에 보낼 문장 |
|---|---|
| 수업 예제 다시 만들기 | 보리로 8강 예제 만들어 줘. |
| 내 브리핑을 카드와 쇼츠로 만들기 | 보리로 이 브리핑을 카드뉴스랑 쇼츠로 만들어 줘. |
| 카드만 만들기 | 보리로 첨부한 보고서를 움직이는 카드 6장으로 만들어 줘. |
| 쇼츠만 만들기 | 보리로 이 브리핑을 쇼츠로만 만들어 줘. |

내 자료를 쓸 때는 같은 메시지에 본문을 붙이거나 파일을 첨부합니다. 업무 자료에서 공개해도 되는 내용만 골라 주세요.

## 결과 확인하기

오픈클로가 작업 폴더에 매번 새 `보리-…` 폴더를 만듭니다.

| 파일 | 쓰임 |
|---|---|
| `cards/board.png` | 여섯 장의 제목과 숫자를 한눈에 확인합니다. |
| `cards/instagram/01.mp4` ~ `06.mp4` | 인스타그램에서 움직이도록 순서대로 선택합니다. 한 장당 6초, 1080×1350입니다. |
| `cards/gif/` | GIF 재생을 지원하는 곳에서 쓰는 반복 움짤입니다. |
| `cards/png/`, `cards/jpeg/` | 정지 이미지입니다. |
| `cards/instagram.txt`, `cards/threads.txt` | 게시 전 수정할 수 있는 본문입니다. |
| `shorts/shorts.mp4` | 1080×1920 세로 영상입니다. 같은 폴더에 표지와 자막, 대본이 있습니다. |
| `verified.json` | 파일 규격과 움직임 검사를 마친 뒤 생깁니다. |

**수업 예제**는 한빛부품의 [가상 시세표](./bori-brief/scripts/data.csv)를 씁니다. 보리와 파랑이가 같은 종가를 보고도 다르게 말하는 이유를 19컷, 약 38초로 풀었습니다. 합성 음성과 배경음이 들어 있습니다.

**내 브리핑**은 오픈클로가 원문을 여섯 장으로 정리합니다. 각 장의 제목과 핵심어, 설명을 자막으로 보여 주고 배경음을 넣어 36초 쇼츠를 만듭니다. 새 내레이션은 자동으로 생성하지 않습니다. [고객지원 브리핑 예시](./bori-brief/references/example.json)를 참고하세요.

<a id="publish"></a>

## 만든 카드를 스레드·인스타그램에 올리기

**1. 설치하고 점검하세요.** 위 ②·③ ZIP을 오픈클로에 첨부한 뒤 아래처럼 요청합니다. `cards` 폴더가 여러 개면 원하는 경로를 함께 알려 주세요.

> 첨부한 두 게시 스킬을 작업 폴더에 설치해 줘. 방금 만든 cards 폴더를 두 플랫폼용으로 오프라인 점검만 해 줘. 외부로 전송하거나 게시하지 마.

**2. 본인 계정을 연결하세요.** [스레드 연결](./threads-card-carousel/references/guide.md)과 [인스타그램 연결](./instagram-graph-video-carousel/references/guide.md)은 별개입니다. 스레드는 Threads 사용자 토큰, 인스타그램은 Facebook 페이지에 연결된 프로페셔널 계정과 Facebook Login 토큰이 필요합니다. 토큰은 채팅이 아닌 개인 터미널의 숨김 입력창이나 비밀 관리자로 입력하세요. 계정명과 공개할 원고를 먼저 확인하세요.

**3. 게시할 플랫폼만 요청하세요.** 아래는 실제 공개되는 요청입니다. `내계정`은 본인 아이디로 바꾸세요.

- **스레드** — “이 cards 폴더의 JPEG 6장과 threads.txt를 @내계정 스레드에 한 글로 게시해 줘. 사진은 내가 제공한 공개 URL 목록을 사용해 줘.” [쓰레드 스킬](./threads-card-carousel/SKILL.md)은 원고에 `---` 구분 줄을 두 개 넣으면 2장씩 세 글로 이어 올립니다. URL이 없으면 공개 가능한 자료에 한해 외부 임시 호스팅 동의가 별도로 필요합니다.
- **인스타그램** — “이 cards 폴더의 영상 6장과 instagram.txt를 @내계정 인스타그램에 Graph API로 한 게시물에 올려 줘.” [인스타 스킬](./instagram-graph-video-carousel/SKILL.md)은 별도 호스팅 없이 Meta에 직접 전송합니다.

**4. 결과를 확인하세요.** 게시물 링크를 열어 계정, 순서, 본문과 첨부 수를 확인합니다. 응답이 끊기면 “같은 폴더로 게시 상태만 조회해 줘. 다시 올리지 마.”라고 요청하세요. 작업 기록은 본인 PC에만 보관합니다.

## ZIP 첨부가 안 될 때

1. 각 ZIP을 풀고 `bori-brief`, `threads-card-carousel`, `instagram-graph-video-carousel` 중 필요한 폴더를 오픈클로 작업 폴더의 `skills` 안에 넣습니다. `skills/스킬이름/SKILL.md`가 보여야 합니다.
2. 새 대화를 열고 “보리로 8강 예제 만들어 줘”라고 요청합니다.
3. 스킬을 찾지 못하면 같은 프로필에서 `openclaw skills info bori-brief`로 확인합니다.

보리 제작 스킬에는 Node.js 22 이상과 npm이 필요합니다. 첫 실행에만 npm에서 그림과 영상 제작 도구를 내려받아 작업 폴더에 보관합니다. 글꼴, 캐릭터 그림 코드와 예제 음원은 ZIP에 포함되어 있습니다. 설치가 중단되면 인터넷 연결과 npm을 확인하고 새 작업 폴더에서 실행하세요.

<details>
<summary>직접 실행하는 방법과 자료 출처</summary>

오픈클로 작업 폴더에서 실행합니다. 첫 줄은 수업 예제, 둘째 줄은 다른 브리핑을 시험할 때 쓰는 명령입니다.

```sh
node "skills/bori-brief/scripts/render.cjs" all
node "skills/bori-brief/scripts/render.cjs" all --input "skills/bori-brief/references/example.json"
```

- 카드만 만들 때는 `all`을 `cards`로, 쇼츠만 만들 때는 `shorts`로 바꿉니다.
- [맞춤 브리핑 작성법](./bori-brief/references/briefing.md)에 입력 항목과 길이 제한이 있습니다.
- 예제 대화와 해설은 Supertonic 3의 합성 음성입니다. 배경음과 효과음은 수업용으로 합성했습니다. 글꼴은 Pretendard, Gaegu, Black Han Sans를 사용했습니다. [글꼴 라이선스](./bori-brief/scripts/fonts/OFL.txt)를 함께 제공합니다.

</details>
