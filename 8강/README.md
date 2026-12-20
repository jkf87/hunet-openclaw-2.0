# 8강 · 브리핑을 스레드·인스타 게시물로 만들어 올리기

[**보리와 파랑이 스킬 내려받기 · ZIP**](https://github.com/jkf87/hunet-openclaw-2.0/releases/download/lesson-08-v1.0.0/bori-brief.zip)　[스킬 구성 보기](./bori-brief/SKILL.md)

ZIP을 오픈클로에 첨부하고 아래 한 줄을 보내세요.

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

스킬은 파일 제작과 검수까지 진행합니다. 계정 연결과 실제 게시 여부는 결과를 검토한 뒤 결정하세요.

## ZIP 첨부가 안 될 때

1. ZIP을 풀고 `bori-brief` 폴더 전체를 사용 중인 오픈클로 작업 폴더의 `skills` 안에 넣습니다. `skills/bori-brief/SKILL.md`가 보여야 합니다.
2. 새 대화를 열고 “보리로 8강 예제 만들어 줘”라고 요청합니다.
3. 스킬을 찾지 못하면 같은 프로필에서 `openclaw skills info bori-brief`로 확인합니다.

Node.js 22 이상과 npm이 필요합니다. 첫 실행에만 npm에서 그림과 영상 제작 도구를 내려받아 작업 폴더에 보관합니다. 글꼴, 캐릭터 그림 코드와 예제 음원은 ZIP에 포함되어 있습니다. 설치가 중단되면 인터넷 연결과 npm을 확인하고 새 작업 폴더에서 실행하세요.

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
