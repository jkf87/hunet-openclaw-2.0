---
name: krx-stock-valuation
description: KRX 국내 상장주식 가치평가 — 주가 히스토리 위치(백분위·사상고점·52주), DCF(현금흐름)·EPS(PER) 기준 고평가/저평가 판정, 차트 3종·HTML 리포트 생성. 종목코드(예: 005930)만 있으면 실행.
---

# KRX 종목 가치평가 (pykrx·DCF·PER)

## 목표
국내 상장 종목(6자리 종목코드)에 대해 ① 전체 주가 히스토리에서 현재 위치 ② 현금흐름(DCF) 기준 가치 ③ EPS·PER 기준 가치를 계산해 차트 3장 + HTML 리포트로 보고한다.
성공 기준: result.json의 price가 최근 종가와 일치하고 차트 PNG(가능한 만큼)과 report.html이 생성되었으며, 요약 메시지가 사용자에게 전달되었을 때.

## 사전 준비 (1회)
- 인터프리터는 반드시 `C:\Python314\python.exe` (기본 python 3.15는 pandas 바이너리 휠이 없어 설치 실패함).
- 최초 1회 설치 (한글 사용자명 경로에서 pip 임시디렉터리가 깨지므로 TMP 교체 필수):
  `New-Item -ItemType Directory -Force -Path C:\temp_pip | Out-Null; $env:TMP='C:\temp_pip'; $env:TEMP='C:\temp_pip'; C:\Python314\python.exe -m pip install --quiet pykrx matplotlib requests`
- 모든 실행에 \`-X utf8\ ` 옵션과 env PYTHONIOENCODING=utf-8 을 함께 사용.

## 절차
스킬 루트(이 문서 위치): `<YOUR_SKILL_ROOT>` — 아래 <ROOT>로 표기. 작업 디렉터리는 아무 곳이나 무관.

1. **수집** — \`C:\Python314\python.exe -X utf8 <ROOT>\scripts\krx_fetch.py <티커> \`
   산출: daily.csv(약 12년치 수정주가), months.csv(1990년대~병합 월봉), financials.json(EPS·FCF·순현금·주식수·와이즈리포트 컨센서스).
   출력의 FETCH_SUMMARY_JSON에서 price·eps_annual·fcf_ttm·warnings 확인. price가 실제 시세와 다르면 진행하지 말고 원인 확인.
   (pykrx가 "KRX 로그인 실패"를 출력해도 정상 — 펀더멘털 API만 해당되고 일봉 수집은 무관.)
2. **분석** — \`C:\Python314\python.exe -X utf8 <ROOT>\scripts\krx_valuate.py <티커> \`
   기본값: WACC 10%, 종성장 2%, PER 밴드 5년, 시나리오 FCF = TTM의 15/35/70%(과거 5년 평균 하한), 확률가중 25/50/25.
   사이클 업종(반도체·석유화학·운송·조선)은 컨센서스 신뢰도에 따라 --bear-fcf/--base-fcf/--bull-fcf(조원 단위)로 재조정하고, 소형·고변동 종목은 --wacc 0.12~0.15 상향. --price로 기준가 재지정 가능.
   결과는 VALUATION_RESULT_JSON으로 stdout에도 출력됨.
3. **리포트** — \`C:\Python314\python.exe -X utf8 <ROOT>\scripts\krx_report.py <티커> \`
4. **전달** — message(action=send)에 chart1_history.png, chart2_per_band.png(존재 시), chart3_valuation.png, report.html을 attachments로 첨부하고 채팅에 요약 전송(현재 위치→PER→DCF→종합 판정 순서, "투자 참고용" 고지 포함).

## 자동 판정 기준
- 가격 위치: 전체 히스토리 백분위 90%↑ 상위·가격 높음 / 70~90% 중상위 / 그 외 중하위
- PER: 밴드 내 백분위 20%↓ 저평가 / 80%↑ 고평가 / 그 외 중립 (당해 EPS는 확정 분기 합, 없으면 TTM)
- DCF: 확률가중 가치 대비 현재가 +15%↑ 고평가 쪽 / -15%↓ 저평가 쪽 / 그 외 적정

## 데이터 소스와 한계
- 일봉 KRX(pykrx·수정주가·3000거래일 제한), 월봉 Yahoo Finance+Naver 병합(병합 방식은 months.csv 생성물의 monthly_source에 기록), 재무 stockanalysis.com(대형·중형주 중심), 컨센서스 네이버 와이즈리포트(커버 종목 한정).
- stockanalysis 미커버 소형주 → financials.json warnings에 남음, DCF는 생략되고 PER은 TTM/와이즈리포트 기준만 계산됨.
- 와이즈리포트 컨센서스 없음 → eps_est 공백, EPS×PER 맵은 당해 EPS만 표시.
- 최근 상장주 → months.csv 히스토리가 짧음, 백분위 해석 시 히스토리 기간(result.json history.years)을 반드시 명시.
- 우선주 티커(예: 005935)는 보통주 기준 EPS로 PER이 계산되므로 해석 주의.
- KRX 로그인이 필요한 공식 데이터가 꼭 필요하면 ego-browser(ego lite) 스킬로 정보데이터시스템 접근을 고려.

## 함정 (실제로 겪음)
- PowerShell 2>&1에서 stderr 경고가 NativeCommandError로 번져 종료코드가 1로 표시될 수 있음 → 성공 판정은 FETCH_DONE / VALUATE_DONE / REPORT_DONE 마지막 라인과 result.json 존재로 한다.
- 월봉 병합 비율이 0.5~2.0 범위 밖이면 Naver 최근 10년만 사용됨(monthly_source 확인).
- 기본 python(3.15)로 실행하면 pandas 설치/임포트가 아예 안 됨.
- matplotlib 한글 폰트는 Malgun Gothic 자동 사용(미기재 폰트 후보 경고는 무해하며 스크립트가 필터링함).
