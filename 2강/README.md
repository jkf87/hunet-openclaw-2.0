# 2강 — Gmail 새 메일 자동 알림 연동

## 강의 개요

Gmail 받은편지함에 새 메일이 도착하면 OpenClaw 에이전트가 즉시 읽고 요약해서 텔레그램 등 채널로 자동 알림을 보내주는 연동을 구축합니다.

**연동 구조:**

```
새 메일(Gmail INBOX)
 → Google Pub/Sub 토픽(gog-gmail-watch)이 감지
 → Tailscale Funnel(https://<host>.ts.net/gmail-pubsub)로 push
 → gog gmail watch serve (127.0.0.1:8788) 수신
 → OpenClaw Gateway hooks (/hooks/gmail)로 전달
 → 커스텀 매핑(gmail-notify)이 지정한 에이전트가 요약
 → 매핑에 지정된 채널/수신자(예: Telegram DM)로 알림 전달
```

## 실습 자료

- **[gmail-gog-integration/SKILL.md](./gmail-gog-integration/SKILL.md)** — 전체 설정 절차 10단계 + 실제 현장에서 발견된 함정 12개 + 증상별 진단표

이 스킬 하나로 Windows(한글 사용자명 경로 포함) 환경에서 처음부터 알림 도착까지 약 30분에 설정할 수 있습니다. 브라우저에서 수행할 일(OAuth 클라이언트 생성, 계정 인증, gcloud 로그인)만 사용자가 직접 하고 나머지는 에이전트가 진행합니다.

## 학습 포인트

1. **OpenClaw hooks와 외부 이벤트 연동** — Pub/Sub → watcher → Gateway 훅 파이프라인
2. **gog(gogcli)로 Google Workspace 접근** — Personal mode OAuth 클라이언트
3. **세션키 보안 정책** — 템플릿 세션키와 allowedSessionKeyPrefixes
4. **알림 전달 명시** — 격리 세션 매핑에서 delivery/channel/to 지정
5. **장애 진단** — 로그에서 성공 판정 기준 찾기 (`gmail watcher started`, `delivered:true`)

## 참고

- 이 절차는 2026-12-19 실제 환경(Windows 11, 한글 사용자명, Tailscale, Telegram 멀티 계정 게이트웨이)에서 전 단계 검증 후 작성되었습니다.
- 2027-02-01부터 Google Workspace AI Tools Addendum 시행에 따라 AI 에이전트의 직접 REST 접근이 제한될 수 있습니다 (스킬 문서 '보안 참고' 참조).
