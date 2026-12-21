# -*- coding: utf-8 -*-
"""KRX 종목 가치평가 리포트 생성기
Usage: python krx_report.py <ticker> [--indir DIR] [--outdir DIR]
입력: result.json (krx_valuate.py 산출물) + 차트 PNG
산출: report.html
"""
import sys, os, json, re, argparse
sys.stdout.reconfigure(encoding="utf-8")

def fnum(v):
    return f"{v:,.0f}"

CSS = """
body { font-family: 'Malgun Gothic', sans-serif; max-width: 1080px; margin: 24px auto; padding: 0 16px; color: #222; line-height: 1.55; }
h1 { font-size: 22px; border-bottom: 3px solid #1a5fb4; padding-bottom: 8px; }
h2 { font-size: 17px; color: #1a5fb4; margin-top: 34px; }
.badge { display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 12px; color: #fff; margin-right: 6px; }
.b-red { background: #e01b24; } .b-blue { background: #1a5fb4; } .b-green { background: #26a269; } .b-amber { background: #c8880a; }
table { border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 13.5px; }
th, td { border: 1px solid #ddd; padding: 6px 10px; text-align: right; }
th { background: #f2f4f7; text-align: center; }
td:first-child, th:first-child { text-align: left; }
img { width: 100%; border: 1px solid #eee; border-radius: 6px; margin: 8px 0; }
.hl { color: #e01b24; font-weight: bold; }
.pos { color: #26a269; font-weight: bold; }
.note { font-size: 12px; color: #777; }
.box { background: #f6f8fa; border-left: 4px solid #1a5fb4; padding: 10px 14px; border-radius: 4px; margin: 10px 0; }
"""

def badge(cls, text):
    return f'<span class="badge {cls}">{text}</span>'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--indir", default=None)
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()
    t = re.sub(r"\D", "", args.ticker)
    indir = args.indir or os.path.join(os.path.expanduser("~"), "Downloads", "krx_valuation", t)
    outdir = args.outdir or indir
    with open(os.path.join(indir, "result.json"), encoding="utf-8") as f:
        r = json.load(f)

    name, price, as_of = r["name"], r["price"], r["as_of"]
    h, eps, per, dcf = r["history"], r["eps"], r.get("per"), r.get("dcf")
    notes, warns = r.get("notes", []), r.get("warnings", [])

    # 판정
    if h["pct_all"] >= 90:
        price_j, price_b = "상위 (가격은 높음)", "b-red"
    elif h["pct_all"] >= 70:
        price_j, price_b = "중상위", "b-amber"
    else:
        price_j, price_b = "중하위", "b-green"
    if per and per.get("hist_pct") is not None:
        if per["hist_pct"] <= 20:
            per_j, per_b = "저평가", "b-green"
        elif per["hist_pct"] >= 80:
            per_j, per_b = "고평가", "b-red"
        else:
            per_j, per_b = "중립", "b-blue"
    else:
        per_j, per_b = "판정 불가 (PER 히스토리 부족)", "b-amber"
    if dcf:
        if dcf["cur_vs_weighted_pct"] >= 15:
            dcf_j, dcf_b = "적정~고평가 쪽", "b-red"
        elif dcf["cur_vs_weighted_pct"] <= -15:
            dcf_j, dcf_b = "저평가 쪽", "b-green"
        else:
            dcf_j, dcf_b = "적정", "b-blue"
    else:
        dcf_j, dcf_b = "생략 (데이터 부족)", "b-amber"

    parts = []
    parts.append(f"<h1>{name}({t}) 가치평가 리포트</h1>")
    parts.append(f"<p><b>기준일 {as_of} · 종가 {fnum(price)}원</b> · 분석 범위 {h['start']}~{h['end']} ({h['years']}년)</p>")
    parts.append('<div class="box"><b>한 줄 결론</b> — '
                 f'가격은 전체 히스토리 <b>백분위 {h["pct_all"]}%</b>(사상 최고가 대비 {h["drawdown_52w"]:+.1f}%), '
                 + (f'PER은 최근 밴드 기준 <b>백분위 {per["hist_pct"]}%</b>.' if per and per.get("hist_pct") is not None else "PER 히스토리 부족.")
                 + (f' DCF 확률가중 가치 {fnum(dcf["weighted"])}원 대비 현재가 {dcf["cur_vs_weighted_pct"]:+.1f}%.' if dcf else "")
                 + '</div>')

    img1 = '<img src="chart1_history.png" alt="전체 히스토리">' if os.path.exists(os.path.join(outdir, "chart1_history.png")) else ""
    parts.append(f"""
<h2>① 전체 주가 히스토리 중 현재 위치</h2>
{img1}
<table>
<tr><th>지표</th><th>값</th></tr>
<tr><td>사상 최고가(월봉 종가)</td><td><b>{fnum(h['ath'])}원</b> ({h['ath_date']})</td></tr>
<tr><td>전체 히스토리 백분위</td><td><b>{h['pct_all']}%</b> (최근 10년 일봉 {h['pct_10y']}%)</td></tr>
<tr><td>52주 구간</td><td>{fnum(h['w52_low'])} ~ {fnum(h['w52_high'])}원 (고점 {h['w52_high_date']})</td></tr>
<tr><td>52주 구간 내 위치</td><td>{h['pos52']}% (하단에서)</td></tr>
<tr><td>52주 고점 대비</td><td class="hl">{h['drawdown_52w']:+.1f}%</td></tr>
</table>
<p class="note">월봉 소스: {h.get('monthly_source')}</p>
""")

    if dcf:
        parts.append(f"""
<h2>② 현금흐름(DCF) 기준 가치평가</h2>
<table>
<tr><th>시나리오</th><th>주당 가치</th><th>현재가 대비</th></tr>
<tr><td>Bear (사이클 급반락)</td><td>{fnum(dcf['bear'])}원</td><td>{(price/dcf['bear']-1)*100:+.1f}%</td></tr>
<tr><td>Base (부분 지속)</td><td>{fnum(dcf['base'])}원</td><td>{(price/dcf['base']-1)*100:+.1f}%</td></tr>
<tr><td>Bull (컨센 반영)</td><td>{fnum(dcf['bull'])}원</td><td>{(price/dcf['bull']-1)*100:+.1f}%</td></tr>
<tr><td><b>확률가중 (25/50/25)</b></td><td><b>{fnum(dcf['weighted'])}원</b></td><td class="hl"><b>{dcf['cur_vs_weighted_pct']:+.1f}%</b></td></tr>
</table>
<p class="note">가정: WACC {dcf['wacc']*100:.0f}% · 종성장 {dcf['growth']*100:.0f}% · 순현금 {dcf['net_cash']:,.0f}조 · TTM FCF {dcf['fcf_ttm']:,.0f}조 · 발행주식 {dcf['shares']/1e8:,.2f}억주</p>
""")

    if per:
        est_rows = "".join(
            f"<tr><td>{y}E 컨센서스 EPS {fnum(eps['eps_est'][y])}원</td><td>{per['per_est'].get(y, 'N/A')}배</td><td>{'저평가' if per['per_est'].get(y,99) < 8 else '사이클 유지 가정'}</td></tr>"
            for y in sorted(eps.get("eps_est", {}))
        )
        band_img = '<img src="chart2_per_band.png" alt="PER 밴드">' if os.path.exists(os.path.join(outdir, "chart2_per_band.png")) else ""
        stats_html = ""
        if per.get("mean"):
            stats_html = f"<tr><td>PER 밴드 ({r.get('band_start','최근')}~)</td><td>범위 {per['min']}~{per['max']}배 · 평균 {per['mean']}배 · ±1σ {per['m1s']}/{per['p1s']}배</td></tr>"
        parts.append(f"""
<h2>③ EPS·PER 기준 가치평가</h2>
{band_img}
<table>
<tr><th>구분</th><th>EPS</th><th>현재 PER</th><th>의미</th></tr>
<tr><td>당해연도 (확정 분기 합)</td><td>{fnum(eps['eps_ytd'])}원</td><td><b>{per.get('now')}배</b></td><td>{'히스토리 백분위 ' + str(per['hist_pct']) + '%' if per.get('hist_pct') is not None else '밴드 비교 불가'}</td></tr>
{est_rows}
</table>
{stats_html and f'<p class="note">{stats_html}</p>'}
""")

    mult = [5, 8, 10, 12, 15, 20]
    refs = []
    if eps.get("eps_ytd") and eps["eps_ytd"] > 0:
        refs.append(("당해EPS", eps["eps_ytd"]))
    for y in sorted(eps.get("eps_est", {})):
        if eps["eps_est"][y] > 0:
            refs.append((f"{y}E", eps["eps_est"][y]))
    if refs:
        head = "".join(f"<th>{lbl} {fnum(v)}원</th>" for lbl, v in refs)
        rows = "".join(
            "<tr><td>" + str(m) + "배</td>" + "".join(f"<td>{fnum(v*m)}</td>" for _, v in refs) + "</tr>"
            for m in mult
        )
        parts.append(f"""
<h2>④ EPS × PER 목표주가 맵</h2>
<table><tr><th>PER</th>{head}</tr>{rows}</table>
<p class="note">현재가 {fnum(price)}원 기준. 사이클 업종은 저점 PER(5~8배), 안정 업종은 평균 PER(10~15배) 기준이 통례.</p>
""")

    c3 = '<img src="chart3_valuation.png" alt="가치평가 요약">' if os.path.exists(os.path.join(outdir, "chart3_valuation.png")) else ""
    parts.append(f"""
<h2>⑤ 종합 판정</h2>
{c3}
<table>
<tr><th>관점</th><th>판정</th><th>근거</th></tr>
<tr><td>가격 위치 (전체 히스토리)</td><td>{badge(price_b, price_j)}</td><td>백분위 {h['pct_all']}%</td></tr>
<tr><td>EPS·PER 기준</td><td>{badge(per_b, per_j)}</td><td>{('PER ' + str(per.get('now')) + '배, 백분위 ' + str(per.get('hist_pct')) + '%') if per else '데이터 부족'}</td></tr>
<tr><td>현금흐름(DCF) 기준</td><td>{badge(dcf_b, dcf_j)}</td><td>{('확률가중 가치 대비 ' + str(dcf['cur_vs_weighted_pct']) + '%') if dcf else '데이터 부족'}</td></tr>
</table>
""")

    note_html = "".join(f"<li>{n}</li>" for n in notes)
    warn_html = "".join(f"<li>⚠ {w}</li>" for w in warns)
    parts.append(f"""
<h2>데이터·방법론</h2>
<ul class="note">
<li>일봉: KRX(pykrx, 수정주가, 약 12년) · 월봉: Yahoo Finance+Naver 병합 · 재무: stockanalysis.com · 컨센서스: 네이버 와이즈리포트</li>
{note_html}
{warn_html}
<li>본 자료는 정보 제공 목적이며 투자 권유가 아닙니다. 시나리오 가정이 결과를 좌우합니다.</li>
</ul>
""")

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>{name}({t}) 가치평가 리포트 — {as_of}</title>
<style>{CSS}</style>
</head>
<body>
{''.join(parts)}
</body>
</html>"""
    with open(os.path.join(outdir, "report.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("REPORT_DONE", os.path.join(outdir, "report.html"))

if __name__ == "__main__":
    main()
