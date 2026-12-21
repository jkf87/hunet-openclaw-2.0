# 휴넷 오픈클로 2.0 — 강좌 자료

OpenClaw 2.0 활용 강좌의 자료 저장소입니다. 각 강의별 자료는 강의 폴더(`1강/`, `2강/`, ...)에 정리됩니다.

## 강의 목록

| 강의 | 주제 | 자료 |
|---|---|---|
| 2강 | Gmail 새 메일 자동 알림 연동 (gog + Pub/Sub + hooks) | [2강/](./2강/) |
| 4강 | 로컬 폴더 트리맵 뷰어 + 다운로드 폴더 자동 정리 (스캔·임베드·검증·중복·분류·넘버링) | [4강/](./4강/) |
| 6강 | KRX 국내 주식의 주가 위치와 기업 가치 분석 (현금흐름 DCF·EPS·PER) | [6강/](./6강/) |
| 8강 | 브리핑을 스레드·인스타 게시물로 만들어 올리기 · 보리와 파랑이 카드뉴스와 쇼츠 | [8강 실습 안내](./8강/) · [보리 ZIP](https://github.com/jkf87/hunet-openclaw-2.0/releases/download/lesson-08-v1.0.0/bori-brief.zip) · [스레드 ZIP](./8강/downloads/threads-card-carousel.zip?raw=1) · [인스타 ZIP](./8강/downloads/instagram-graph-video-carousel.zip?raw=1) |

## 자료 사용 방법

각 강의 폴더 안의 `<스킬이름>/SKILL.md`는 OpenClaw 스킬 형식입니다. 실습 환경에 설치하려면:

```powershell
# 스킬 폴더를 OpenClaw 전역 스킬 루트로 복사
Copy-Item -Recurse ".\2강\gmail-gog-integration" "$env:USERPROFILE\.openclaw\skills\gmail-gog-integration"

# 새 세션에서 스킬 로드 확인
openclaw skills list
```

설치 후 채팅에서 "Gmail 연동 설정 시작해줘" 같은 요청을 하면 에이전트가 이 스킬의 절차를 따라 진행합니다.
