# 4강 — 로컬 폴더 트리맵 뷰어 + 다운로드 폴더 자동 정리

## 강의 개요

Downloads(또는 임의의 로컬 폴더)를 한 번의 스캔으로 **오프라인 트리맵 HTML 파일 하나**로 시각화하고, 중복 파일 정리·종류별 분류·사용빈도 넘버링까지 자동화합니다.

**결과물 구조:**

```
폴더트리맵.html (단일 파일, 데이터 내장)
  사각형 넓이 = 파일 크기 · 색 = 종류(이미지/문서/압축/…)
  폴더 클릭 확대 · 경로 표시줄 · 검색 · 최소 크기 필터
  🗑 정리 모드 — 타일 선택 후 즉시 삭제 또는 휴지통 이동 .bat 생성

organize_downloads.ps1 (자동 정리)
  1) MD5가 일치하는 중복 파일(1MB 이상)만 휴지통으로 이동
  2) 확장자 기준 분류: 설치·실행/문서/이미지/동영상/오디오/압축/코드·개발/기타
  3) 카테고리 폴더를 사용빈도 순으로 01_ ~ 99_ 넘버링 (매 실행 재계산)

매일 09:00 자동 실행 — OpenClaw 자동화(cron + 스크립트 페이로드, 모델 턴 없음)
```

## 실습 자료

- **[local-folder-treemap/SKILL.md](./local-folder-treemap/SKILL.md)** — 스캔→임베드→검증 절차, 실전 함정(JSON 안의 닫는 태그 이스케이프, UTF-8 BOM, 휴지통 원칙), 정리·자동화 스킬 정의
- **[local-folder-treemap/tools/](./local-folder-treemap/tools/)** — 바로 실행 가능한 3종 세트
  - treemap_template.html — 플레이스홀더 포함 템플릿
  - inject_treemap.ps1 — 스캔 JSON을 템플릿에 주입해 폴더트리맵.html 생성
  - organize_downloads.ps1 — 분류 + 중복 정리 + 사용빈도 넘버링

## 학습 포인트

1. **한 번의 스캔, 하나의 파일** — 수천 개 파일 정보를 JSON으로 임베드해 file:// 로 열리는 오프라인 뷰어 만들기
2. **임베드 함정** — JSON 안의 `</`는 `<\/`로 이스케이프(인라인 script 탈출 방지), 최종 HTML은 UTF-8 no BOM, 한글 .ps1은 UTF-8 **BOM 필수**
3. **검증 계약** — 성공 판정: `<!DOCTYPE html>` 시작 + 플레이스홀더 0개 + 파일 수·총 크기가 스캔과 일치
4. **안전한 자동 정리** — 같은 크기 → MD5 해시 → 원본 외 휴지통 이동. 해시가 다른 버전은 절대 자동 삭제하지 않고 목록만 제시
5. **자동화 설계** — 판단이 필요 없는 반복 작업은 모델 턴 없는 스크립트 페이로드로 (가볍고 안정적)

## 수동 실행 (스킬 없이 스크립트만)

```powershell
cd .\local-folder-treemap\tools

# 1) 정리 (분류·중복·넘버링) — %TEMP%\oc_treemap_scan.json 갱신
powershell -NoProfile -ExecutionPolicy Bypass -File .\organize_downloads.ps1

# 2) 트리맵 생성 (기본: Downloads → Downloads\폴더트리맵.html)
powershell -NoProfile -ExecutionPolicy Bypass -File .\inject_treemap.ps1

# 다른 폴더를 대상으로 (스캔 JSON은 organize가 만든 것 사용)
powershell -NoProfile -ExecutionPolicy Bypass -File .\inject_treemap.ps1 -RootPath "D:\자료"
```

## 설치 (OpenClaw 스킬로)

```powershell
Copy-Item -Recurse ".\local-folder-treemap" "$env:USERPROFILE\.openclaw\skills\local-folder-treemap"
```

설치 후 채팅에서 "Downloads 트리맵 만들어줘" / "다운로드 폴더 정리해줘" 같은 요청을 하면 에이전트가 이 스킬의 절차를 따라 진행합니다.

## 안전 원칙

- 삭제는 항상 **휴지통** 경유(복구 가능). 스크립트에 영구 삭제 없음
- 같은 크기라도 해시가 다르면(버전 차이) 지우지 않고 목록만 제시
- .git/, node_modules/, 에이전트 상태 폴더(.openclaw/)는 분류·중복 대상에서 제외

## 참고

- 이 절차는 2026-12-19 실제 환경(Windows 11, 한글 사용자명, 파일 6,513개 · 865MB 스캔)에서 전 단계 검증 후 작성되었습니다.
- 검증 기록: 중복 2개(247MB) 휴지통 이동 → 전체 정리 48개 항목 이동(실패 0) → 카테고리 6개 넘버링 → 매일 09:00 자동화 등록.
