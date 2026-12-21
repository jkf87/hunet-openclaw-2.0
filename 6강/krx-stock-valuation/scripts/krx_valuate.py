# -*- coding: utf-8 -*-
"""KRX 종목 가치평가 분석기 (범용)
Usage: python krx_valuate.py <ticker> [--indir DIR] [--price P] [--wacc 0.10] [--growth 0.02]
      [--bear-fcf 조원] [--base-fcf 조원] [--bull-fcf 조원] [--band-years 5]
입력: krx_fetch.py 산출물 (daily.csv, months.csv, financials.json)
산출: chart1_history.png, chart2_per_band.png, chart3_valuation.png, report.html, result.json
"""
import sys, os, json, re, math, argparse, datetime
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = ["Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans CJK KR", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

def fnum(v):
    return f"{v:,.0f}"

def fpct(v, digits=1):
    return f"{v:+.{digits}f}%"

def log_ticks(ax, lo, hi):
    ticks = []
    e = math.floor(math.log10(max(lo, 1e-9)))
    while 10 ** e <= hi * 1.001:
        for m in (1, 2, 5):
            v = m * 10 ** e
            if lo <= v <= hi:
                ticks.append(v)
        e += 1
    if ticks:
        ax.set_yticks(ticks)
    ax.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda x, _: f"{int(x):,}"))

def dcf(fcf_schedule, wacc, g, net_cash, shares):
    pv = sum(f / (1 + wacc) ** i for i, f in enumerate(fcf_schedule, start=1))
    tv = fcf_schedule[-1] * (1 + g) / (wacc - g)
    pv_tv = tv / (1 + wacc) ** len(fcf_schedule)
    ev = pv + pv_tv
    return (ev + net_cash) / shares, ev

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--indir", default=None)
    ap.add_argument("--name", default=None)
    ap.add_argument("--price", type=float, default=None)
    ap.add_argument("--wacc", type=float, default=0.10)
    ap.add_argument("--growth", type=float, default=0.02)
    ap.add_argument("--bear-fcf", type=float, default=None, help="Bear 정상화 FCF(조원)")
    ap.add_argument("--base-fcf", type=float, default=None, help="Base 정상화 FCF(조원)")
    ap.add_argument("--bull-fcf", type=float, default=None, help="Bull 정상화 FCF(조원)")
    ap.add_argument("--band-years", type=int, default=5)
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()

    t = re.sub(r"\D", "", args.ticker)
    indir = args.indir or os.path.join(os.path.expanduser("~"), "Downloads", "krx_valuation", t)
    outdir = args.outdir or indir
    os.makedirs(outdir, exist_ok=True)

    with open(os.path.join(indir, "financials.json"), encoding="utf-8") as f:
        fin = json.load(f)
    daily = pd.read_csv(os.path.join(indir, "daily.csv"), index_col=0, parse_dates=True)
    months = None
    mp = os.path.join(indir, "months.csv")
    if os.path.exists(mp):
        months = pd.read_csv(mp, index_col=0, parse_dates=True)
    d_close = daily["close"].dropna().sort_index()

    name = args.name or fin.get("name") or t
    as_of = fin.get("as_of") or str(d_close.index[-1].date())
    CUR = args.price or fin.get("price") or float(d_close.iloc[-1])
    cur_year = datetime.date.today().year
    notes, warns = [], list(fin.get("warnings") or [])

    # ---------- EPS 정리 ----------
    eps_y = {int(k): v for k, v in (fin.get("eps_annual") or {}).items() if v is not None}
    for row in fin.get("wise_annual") or []:
        if row.get("kind") == "A" and row.get("eps") is not None:
            eps_y[int(row["year"])] = row["eps"]
    ytd, yq = 0.0, 0
    for row in fin.get("wise_quarterly") or []:
        m = re.match(r"(\d{4})\.", row.get("ym", ""))
        if m and int(m.group(1)) == cur_year and row.get("kind") == "A" and row.get("eps") is not None:
            ytd += row["eps"]
            yq += 1
    eps_ytd = round(ytd) if yq else fin.get("eps_ttm")
    if yq:
        notes.append(f"당해연도 EPS는 {yq}개 분기 확정치 합계({fnum(eps_ytd)}원) 기준")
    elif fin.get("eps_ttm"):
        notes.append("당해연도 EPS는 TTM EPS 기준")
    eps_est = {}
    for row in fin.get("wise_annual") or []:
        if row.get("kind") == "E" and row.get("eps") is not None:
            eps_est[int(row["year"])] = row["eps"]

    # ---------- 1) 가격 위치 ----------
    if months is not None and len(months):
        m_close = months["close"].dropna().sort_index()
    else:
        m_close = d_close.resample("M").last().dropna()
        notes.append("장기 월봉 없음 — 일봉 리샘플로 대체(히스토리 짧을 수 있음)")
    ath = float(m_close.max())
    ath_date = m_close.idxmax()
    pct_all = float((m_close < CUR).mean() * 100)
    hist_years = (m_close.index[-1] - m_close.index[0]).days / 365.25
    d52 = d_close.tail(252)
    w52_high, w52_low = float(d52.max()), float(d52.min())
    w52_high_date = d52.idxmax()
    pos52 = (CUR - w52_low) / (w52_high - w52_low) * 100 if w52_high > w52_low else 50
    dd52 = (CUR / w52_high - 1) * 100
    d10 = d_close.tail(2520)
    pct_10y = float((d10 < CUR).mean() * 100)

    # ---------- 2) PER 밴드 ----------
    has_band = bool(eps_y) and eps_ytd is not None and eps_ytd > 0
    if has_band:
        years_avail = sorted(eps_y)
        band_start = max(years_avail[0], cur_year - args.band_years)
        sub = d_close[d_close.index >= f"{band_start}-01-01"]
        if len(sub) < 40:
            has_band = False
            warns.append("PER 밴드용 일봉 부족")
        else:
            eps_daily = pd.Series(
                [eps_y.get(dt.year, np.nan) if dt.year < cur_year else eps_ytd for dt in sub.index],
                index=sub.index,
            )
            pos_eps = eps_daily.where(eps_daily > 0)
            per_daily = (sub / pos_eps).dropna()
            neg_share = 1 - len(per_daily) / len(sub)
            if neg_share > 0.01:
                notes.append(f"PER 통계에서 적자 구간 {neg_share*100:.0f}% 제외(EPS<=0)")
            if len(per_daily) < 60:
                has_band = False
                warns.append("유효 PER 구간 부족")
    if has_band:
        per_mean = float(per_daily.mean())
        per_std = float(per_daily.std())
        per_min, per_max = float(per_daily.min()), float(per_daily.max())
        per_now = CUR / eps_ytd
        per_pct = float((per_daily < per_now).mean() * 100)
    else:
        per_now = (CUR / eps_ytd) if eps_ytd and eps_ytd > 0 else None
        per_pct = None
    per_est = {y: (CUR / e if e and e > 0 else None) for y, e in eps_est.items()}

    # ---------- 3) DCF ----------
    fcf_fy = {int(k): v for k, v in (fin.get("fcf") or {}).items() if v is not None}
    fcf_ttm = fin.get("fcf_ttm")
    if fcf_ttm is None and fcf_fy:
        fcf_ttm = fcf_fy[max(fcf_fy)]
    shares = fin.get("shares")
    net_cash = fin.get("net_cash")
    if net_cash is None:
        net_cash = 0.0
        warns.append("순현금 미확보→0 가정")
    has_dcf = bool(shares) and bool(fcf_ttm) and fcf_ttm > 0
    scen = None
    if has_dcf:
        fy_vals = [fcf_fy[y] for y in sorted(fcf_fy)][-5:]
        avg5 = float(np.mean(fy_vals)) if fy_vals else None
        bear_f = (args.bear_fcf * 1e12) if args.bear_fcf else max(avg5 or 0, fcf_ttm * 0.15)
        base_f = (args.base_fcf * 1e12) if args.base_fcf else max(fcf_ttm * 0.35, (avg5 or 0) * 1.5)
        bull_f = (args.bull_fcf * 1e12) if args.bull_fcf else fcf_ttm * 0.70
        scheds = {
            "Bear": [bear_f] * 10,
            "Base": [base_f * 1.05 ** i for i in range(10)],
            "Bull": [bull_f * 0.95 ** i for i in range(10)],
        }
        scen = {k: dcf(s, args.wacc, args.growth, net_cash, shares) for k, s in scheds.items()}
        weighted = 0.25 * scen["Bear"][0] + 0.50 * scen["Base"][0] + 0.25 * scen["Bull"][0]
        dcf_prem = (CUR / weighted - 1) * 100
        notes.append(f"DCF 시나리오 FCF(연 1년차): Bear {bear_f/1e12:.0f}조 / Base {base_f/1e12:.0f}조 / Bull {bull_f/1e12:.0f}조 — TTM {fcf_ttm/1e12:.0f}조·5y평균 {(avg5 or 0)/1e12:.0f}조 대비")

    # ---------- 4) EPS x PER 목표주가 ----------
    mult = [5, 8, 10, 12, 15, 20]
    eps_refs = []
    if eps_ytd and eps_ytd > 0:
        eps_refs.append(("당해EPS", eps_ytd))
    for y in sorted(eps_est):
        if eps_est[y] and eps_est[y] > 0:
            eps_refs.append((f"{y}E", eps_est[y]))

    # ---------- 차트 1: 전체 히스토리 ----------
    fig, ax = plt.subplots(figsize=(13, 6.5), dpi=110)
    ax.plot(m_close.index, m_close.values, lw=1.6, color="#1a5fb4", label="월별 종가(수정주가)")
    ax.set_yscale("log")
    log_ticks(ax, float(m_close.min()), float(m_close.max()) * 1.1)
    ax.annotate(f"사상 최고 {fnum(ath)} ({ath_date.date()})", xy=(ath_date, ath),
                xytext=(ath_date, ath * 0.55), fontsize=9, ha="center", color="#555",
                arrowprops=dict(arrowstyle="-", color="#999", lw=0.7))
    ax.axhline(CUR, color="#e01b24", ls="--", lw=1.2)
    ax.annotate(f"현재가 {fnum(CUR)}원 ({as_of})", xy=(m_close.index[2], CUR), fontsize=10,
                color="#e01b24", va="bottom")
    ax.set_title(f"{name}({t}) 전체 주가 히스토리 ({m_close.index[0].year}~{m_close.index[-1].year}, 로그스케일·수정주가)", fontsize=13, pad=12)
    ax.set_ylabel("종가 (원, log)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(loc="upper left")
    fig.text(0.99, 0.01, "출처: KRX·Naver·Yahoo(병합: " + str(fin.get("monthly_source")) + ") | 액분·증자는 수정주가 반영", ha="right", fontsize=8, color="#888")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "chart1_history.png"), bbox_inches="tight")
    plt.close()

    # ---------- 차트 2: PER 밴드 ----------
    chart2_ok = has_band
    if chart2_ok:
        fig, axes = plt.subplots(2, 1, figsize=(13, 9), dpi=110, sharex=True,
                                 gridspec_kw={"height_ratios": [2.2, 1]})
        ax = axes[0]
        levels = [("min", per_min), ("-1σ", per_mean - per_std), ("평균", per_mean),
                  ("+1σ", per_mean + per_std), ("max", per_max)]
        colors = ["#f66151", "#ffbe6f", "#33d17a", "#ffbe6f", "#f66151"]
        for (lbl, p), c in zip(levels, colors):
            ax.plot(sub.index, (pos_eps * p).values, lw=1.0, ls="--", color=c, alpha=0.85,
                    label=f"PER {lbl} ({p:.1f}x)")
        ax.fill_between(sub.index, (pos_eps * (per_mean - per_std)).values,
                        (pos_eps * (per_mean + per_std)).values, color="#62a0ea", alpha=0.12)
        ax.plot(sub.index, sub.values, lw=1.8, color="#1a5fb4", label="종가")
        ax.axhline(CUR, color="#e01b24", ls="--", lw=1.2)
        ax.annotate(f"현재가 {fnum(CUR)}", xy=(sub.index[5], CUR), color="#e01b24", fontsize=10, va="bottom")
        ax.set_yscale("log")
        log_ticks(ax, float(sub.min()), float(sub.max()) * 1.05)
        ax.set_title(f"{name}({t}) PER 밴드 ({band_start}~) — 실적 EPS 기준", fontsize=13, pad=10)
        ax.set_ylabel("주가 (원, log)")
        ax.grid(alpha=0.3, which="both")
        ax.legend(loc="upper left", fontsize=8.5, ncol=2)
        ax2 = axes[1]
        ax2.plot(per_daily.index, per_daily.values, lw=1.4, color="#613583")
        ax2.axhline(per_mean, color="#33d17a", ls="--", lw=1.2, label=f"평균 {per_mean:.1f}x")
        ax2.axhline(per_mean + per_std, color="#ffbe6f", ls="--", lw=1.0, label=f"+1σ {per_mean+per_std:.1f}x")
        ax2.axhline(max(per_mean - per_std, 0), color="#ffbe6f", ls="--", lw=1.0, label=f"-1σ {max(per_mean-per_std,0):.1f}x")
        ax2.axhline(per_now, color="#e01b24", lw=1.6)
        ax2.annotate(f"현재 PER {per_now:.1f}x", xy=(per_daily.index[5], per_now), color="#e01b24",
                     fontsize=10, va="bottom")
        ax2.set_ylabel("PER (배)")
        ax2.grid(alpha=0.3)
        ax2.legend(loc="upper right", fontsize=8.5)
        fig.text(0.99, 0.005, "EPS: 연간 실적(와이즈리포트 우선·stockanalysis 보조), 당해연도는 확정 분기 합 | 적자 구간 PER 제외", ha="right", fontsize=8, color="#888")
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, "chart2_per_band.png"), bbox_inches="tight")
        plt.close()

    # ---------- 차트 3: 가치평가 요약 ----------
    if scen or eps_refs:
        fig, axes = plt.subplots(1, 2 if (scen and eps_refs) else 1, figsize=(13, 5.6), dpi=110)
        if not (scen and eps_refs):
            axes = [axes]
        idx = 0
        if scen:
            ax = axes[idx]; idx += 1
            names = ["Bear\n사이클 급반락", "Base\n부분 지속", "Bull\n컨센 반영", "확률가중"]
            vals = [scen["Bear"][0], scen["Base"][0], scen["Bull"][0], weighted]
            cols = ["#f66151", "#62a0ea", "#33d17a", "#c061cb"]
            bars = ax.bar(names, vals, color=cols, alpha=0.88)
            for b, v in zip(bars, vals):
                ax.annotate(fnum(v), xy=(b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                            textcoords="offset points", ha="center", fontsize=10)
            ax.axhline(CUR, color="#e01b24", ls="--", lw=1.6)
            ax.annotate(f"현재가 {fnum(CUR)}원", xy=(-0.4, CUR * 1.02), color="#e01b24", fontsize=11)
            ax.set_title("DCF(현금흐름) 시나리오별 주당 가치", fontsize=12.5)
            ax.set_ylabel("주당 가치 (원)")
            ax.grid(alpha=0.25, axis="y")
        if eps_refs:
            ax = axes[idx]
            mk = ["o", "s", "^", "D"]
            for i, (lbl, e) in enumerate(eps_refs[:4]):
                ax.plot(mult, [e * m for m in mult], marker=mk[i % 4], ms=5, lw=1.6,
                        color=["#62a0ea", "#33d17a", "#c061cb", "#e5a50a"][i % 4],
                        label=f"{lbl} {fnum(e)}원")
            ax.axhline(CUR, color="#e01b24", ls="--", lw=1.6)
            ax.annotate("현재가", xy=(mult[0] + 0.1, CUR * 1.03), color="#e01b24", fontsize=11)
            ax.set_title("EPS × PER 목표주가 맵", fontsize=12.5)
            ax.set_xlabel("PER (배)")
            ax.set_ylabel("목표주가 (원)")
            ax.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda x, _: f"{int(x):,}"))
            ax.grid(alpha=0.25)
            ax.legend(fontsize=9)
        fig.text(0.99, 0.005, f"DCF 가정: WACC {args.wacc*100:.0f}%·종성장 {args.growth*100:.0f}%·순현금 {net_cash/1e12:,.0f}조·주식 {shares/1e8:,.1f}억주" if scen else "", ha="right", fontsize=8, color="#888")
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, "chart3_valuation.png"), bbox_inches="tight")
        plt.close()

    # ---------- 결과 JSON ----------
    res = {
        "ticker": t, "name": name, "as_of": as_of, "price": CUR,
        "history": {"start": str(m_close.index[0].date()), "end": str(m_close.index[-1].date()),
                    "years": round(hist_years, 1), "monthly_source": fin.get("monthly_source"),
                    "ath": round(ath), "ath_date": str(ath_date.date()),
                    "pct_all": round(pct_all, 1), "pct_10y": round(pct_10y, 1),
                    "w52_low": round(w52_low), "w52_high": round(w52_high),
                    "w52_high_date": str(w52_high_date.date()), "pos52": round(pos52),
                    "drawdown_52w": round(dd52, 1)},
        "eps": {"eps_ytd": eps_ytd, "eps_est": eps_est,
                "eps_annual": {str(k): v for k, v in sorted(eps_y.items())}},
        "per": None,
        "dcf": None,
        "notes": notes, "warnings": warns,
    }
    if has_band:
        res["per"] = {"min": round(per_min, 1), "mean": round(per_mean, 1), "max": round(per_max, 1),
                      "m1s": round(per_mean - per_std, 1), "p1s": round(per_mean + per_std, 1),
                      "now": round(per_now, 1), "hist_pct": round(per_pct, 1),
                      "per_est": {str(y): round(v, 1) for y, v in per_est.items() if v}}
    elif per_now:
        res["per"] = {"now": round(per_now, 1), "hist_pct": None,
                      "per_est": {str(y): round(v, 1) for y, v in per_est.items() if v}}
    if scen:
        res["dcf"] = {"wacc": args.wacc, "growth": args.growth,
                      "fcf_ttm": round(fcf_ttm / 1e12, 1), "net_cash": round(net_cash / 1e12, 1),
                      "shares": shares,
                      "bear": round(scen["Bear"][0]), "base": round(scen["Base"][0]),
                      "bull": round(scen["Bull"][0]), "weighted": round(weighted),
                      "cur_vs_weighted_pct": round(dcf_prem, 1)}
    with open(os.path.join(outdir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    print("VALUATION_RESULT_JSON")
    print(json.dumps(res, ensure_ascii=False))
    print("VALUATE_DONE")

if __name__ == "__main__":
    main()
