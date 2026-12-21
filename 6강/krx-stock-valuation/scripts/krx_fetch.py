# -*- coding: utf-8 -*-
"""KRX 종목 가치평가 데이터 수집기 (범용)
Usage: python krx_fetch.py <ticker> [--outdir DIR]
수집: 일봉(pykrx, 수정주가) / 장기 월봉(Yahoo+Naver 병합) / 재무(stockanalysis, 와이즈리포트)
산출: daily.csv, months.csv, financials.json
"""
import sys, os, json, re, time, argparse, datetime
sys.stdout.reconfigure(encoding="utf-8")
from html import unescape
import requests
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

def http_get(url, params=None, referer=None, timeout=25, retries=2):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    last = None
    for _ in range(retries):
        try:
            r = requests.get(url, params=params, headers=h, timeout=timeout)
            if r.status_code == 200:
                return r
            last = "HTTP %s" % r.status_code
        except Exception as ex:
            last = str(ex)
        time.sleep(1)
    print("WARN: GET failed %s (%s)" % (url, last))
    return None

def strip_tags(s):
    return unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or ""))).strip()

def table_rows(html):
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        cells = [strip_tags(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S | re.I)]
        if any(c != "" for c in cells):
            rows.append(cells)
    return rows

def parse_num(s):
    if s is None:
        return None
    s = s.strip().replace(",", "").replace("%", "")
    if s in ("", "-", "‑", "–", "N/A", "--"):
        return None
    m = re.match(r"^(-?[\d.]+)\s*([KMBT])?$", s)
    if not m:
        return None
    v = float(m.group(1))
    mult = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}.get(m.group(2), 1)
    return v * mult

# ---------- stockanalysis.com ----------
SA_LABELS_MAIN = ["Revenue", "Net Income", "Earnings Per Share", "Net Cash (Debt)", "Total Debt", "Cash & Investments"]
SA_LABELS_CF = ["Operating Cash Flow", "Capital Expenditures", "Free Cash Flow"]

def sa_extract(html, labels):
    out = {}
    years = None
    for cells in table_rows(html):
        if not cells:
            continue
        first = cells[0]
        rest = cells[1:]
        if first == "Fiscal Year":
            years = [c.strip() for c in rest]
            continue
        if first == "Period Ending":
            continue
        label = None
        if first in labels:
            label = first
        else:
            v0 = rest[0].strip() if rest else ""
            is_metric = bool(v0) and not v0.endswith("%") and parse_num(v0) is not None
            if is_metric:
                for lbl in labels:
                    if first.startswith(lbl):
                        label = lbl
                        break
        if label and years:
            for col, val in zip(years, rest):
                v = parse_num(val)
                if v is not None and col:
                    out.setdefault(label, {})[col] = v
    return out

def sa_stats_extract(html, labels):
    out = {}
    for cells in table_rows(html):
        for i in range(len(cells) - 1):
            if cells[i] in labels:
                v = parse_num(cells[i + 1])
                if v is not None:
                    out[cells[i]] = v
    return out

def sa_financials(ticker):
    base = "https://stockanalysis.com/quote/krx/" + ticker
    out = {"warnings": []}
    htmls = {}
    for key, path in (("main", "/financials/"), ("cf", "/financials/cash-flow-statement/"), ("stats", "/statistics/")):
        r = http_get(base + path, referer="https://stockanalysis.com/")
        htmls[key] = (r.text if r is not None else "")
        if r is None:
            out["warnings"].append("stockanalysis %s 페이지 실패" % key)
    if not any(htmls.values()):
        return out
    m = re.search(r"<title>\s*(.*?)(?:\s*\(?KRX|\s*[-|])", htmls["main"] or "")
    out["sa_title"] = m.group(1).strip() if m else None
    main_ext = sa_extract(htmls["main"], SA_LABELS_MAIN) if htmls["main"] else {}
    cf_ext = sa_extract(htmls["cf"], SA_LABELS_CF) if htmls["cf"] else {}
    stats = sa_stats_extract(htmls["stats"], ["Shares Outstanding", "PE Ratio", "PB Ratio", "Forward PE", "Dividend Yield"]) if htmls["stats"] else {}
    MM = 1e6  # SA 금액 단위: Millions KRW
    eps = main_ext.get("Earnings Per Share", {})
    ni = main_ext.get("Net Income", {})
    ocf = cf_ext.get("Operating Cash Flow", {})
    capex = cf_ext.get("Capital Expenditures", {})
    fcf = cf_ext.get("Free Cash Flow", {})
    def by_year(d, mult=1.0):
        r = {}
        for k, v in (d or {}).items():
            ym = re.match(r"^FY\s*(\d{4})$", k)
            if ym:
                r[ym.group(1)] = v * mult
        return r
    def ttm_of(d, mult=1.0):
        v = (d or {}).get("TTM")
        return v * mult if v is not None else None
    net_cash = main_ext.get("Net Cash (Debt)", {}).get("Current")
    out.update({
        "eps_annual": by_year(eps),
        "eps_ttm": ttm_of(eps),
        "net_income": by_year(ni, MM),
        "net_income_ttm": ttm_of(ni, MM),
        "ocf": by_year(ocf, MM),
        "ocf_ttm": ttm_of(ocf, MM),
        "capex": by_year(capex, MM),
        "capex_ttm": ttm_of(capex, MM),
        "fcf": by_year(fcf, MM),
        "fcf_ttm": ttm_of(fcf, MM),
        "net_cash": (net_cash * MM if net_cash is not None else None),
        "shares": stats.get("Shares Outstanding"),
        "sa_stats": stats,
    })
    if not eps:
        out["warnings"].append("stockanalysis EPS 파싱 실패(페이지 구조 변경 가능)")
    return out

# ---------- 와이즈리포트(네이버 코섬서스) ----------
def wise_parse_row(cells):
    if not cells:
        return None
    m = re.match(r"^(\d{4})(?:\.(\d{2}))?\s*\((A|E)\)", cells[0].strip())
    if not m:
        return None
    nums = [parse_num(c) for c in cells[1:]]
    d = {"kind": m.group(3), "year": int(m.group(1))}
    if m.group(2):
        d["ym"] = m.group(1) + "." + m.group(2)
    def g(i):
        return nums[i] if i < len(nums) else None
    d.update({"revenue_eok": g(0), "op_income_eok": g(2), "net_income_eok": g(3),
              "eps": g(4), "per": g(5), "pbr": g(6), "roe": g(7)})
    return d

def wise_fetch(ticker):
    data = {"annual": [], "quarterly": []}
    for frq, key in ((0, "annual"), (1, "quarterly")):
        r = http_get(
            "https://navercomp.wisereport.co.kr/v2/company/cF1002.aspx",
            params={"cmp_cd": ticker, "frq": frq, "rpt": 1, "finGubun": "MAIN", "frqTyp": 0, "cn": ""},
            referer="https://navercomp.wisereport.co.kr/v2/company/c1010001.aspx?cmp_cd=" + ticker,
        )
        if r is None:
            continue
        best = []
        for enc in ("utf-8", "euc-kr"):
            html = r.content.decode(enc, errors="ignore")
            parsed = [wise_parse_row(c) for c in table_rows(html)]
            parsed = [p for p in parsed if p]
            if len(parsed) > len(best):
                best = parsed
        data[key] = best
    return data

# ---------- 시세 ----------
def naver_chart(symbol, timeframe, count):
    r = http_get(
        "https://fchart.stock.naver.com/sise.nhn",
        params={"symbol": symbol, "timeframe": timeframe, "count": count, "requestType": 0},
        referer="https://finance.naver.com/",
    )
    if r is None:
        return None
    for enc in ("utf-8", "euc-kr"):
        xml = r.content.decode(enc, errors="ignore")
        rows = re.findall(r'<item data="(\d{6,8})\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)"', xml)
        if rows:
            fmt = "%Y%m" if len(rows[0][0]) == 6 else "%Y%m%d"
            df = pd.DataFrame(rows, columns=["date", "open", "high", "low", "close", "volume"])
            df["date"] = pd.to_datetime(df["date"], format=fmt)
            for c in ("open", "high", "low", "close", "volume"):
                df[c] = df[c].astype(float)
            return df.sort_values("date").set_index("date")
    return None

def yahoo_monthly(ticker):
    for suffix in (".KS", ".KQ"):
        r = http_get(
            "https://query1.finance.yahoo.com/v8/finance/chart/" + ticker + suffix,
            params={"interval": "1mo", "period1": 600000000, "period2": int(time.time()) + 2592000},
            referer="https://finance.yahoo.com/",
        )
        if r is None:
            continue
        try:
            res = r.json()["chart"]["result"][0]
            ts = res["timestamp"]
            close = res["indicators"]["quote"][0]["close"]
            df = pd.DataFrame({"ts": ts, "close": close}).dropna()
            if len(df) < 24:
                continue
            df["date"] = pd.to_datetime(df["ts"], unit="s")
            s = df.set_index("date")["close"].sort_index()
            return (s, suffix)
        except Exception as ex:
            print("WARN: yahoo parse fail", suffix, ex)
    return (None, None)

def to_monthly(s):
    s = s.dropna().copy()
    s.index = s.index.to_period("M").to_timestamp("M")
    return s[~s.index.duplicated(keep="last")]

def merge_months(naver_m, yahoo_s):
    if yahoo_s is None and naver_m is None:
        return None, "월봉 데이터 없음"
    if yahoo_s is None:
        return naver_m, "Naver(최근 10년)"
    if naver_m is None:
        return yahoo_s, "Yahoo(장기)"
    yhs = to_monthly(yahoo_s)
    nvs = to_monthly(naver_m)
    common = yhs.index.intersection(nvs.index)
    if len(common) == 0:
        merged = pd.concat([yhs[yhs.index < nvs.index[0]], nvs]).sort_index()
        return merged, "Yahoo+Naver(겹침 없음 연결)"
    ratio = float(nvs[common[0]] / yhs[common[0]])
    if not (0.5 < ratio < 2.0):
        return nvs, "Naver만(Yahoo 비율 이상 %.3f)" % ratio
    yh_old = yhs[yhs.index < nvs.index[0]]
    if abs(ratio - 1) > 0.02:
        yh_old = yh_old * ratio
        src = "Yahoo(비율보정 %.3f)+Naver" % ratio
    else:
        src = "Yahoo+Naver(일치)"
    merged = pd.concat([yh_old, nvs]).sort_index()
    return merged, src

def pykrx_daily(ticker):
    info = {"df": None, "price": None, "as_of": None, "name": None}
    try:
        from pykrx import stock
    except Exception as ex:
        print("WARN: pykrx import 실패:", ex)
        return info
    try:
        end = datetime.date.today()
        start = end - datetime.timedelta(days=4600)
        df = stock.get_market_ohlcv(start.strftime("%Y%m%d"), end.strftime("%Y%m%d"), ticker)
        if df is None or len(df) == 0:
            print("WARN: pykrx 일봉 없음(티커 확인 필요)")
            return info
        df = df.iloc[:, :6]
        df.columns = ["open", "high", "low", "close", "volume", "chg"][: df.shape[1]]
        df.index.name = "date"
        info["df"] = df
        info["price"] = float(df["close"].iloc[-1])
        info["as_of"] = str(df.index[-1].date())
        try:
            info["name"] = stock.get_market_ticker_name(ticker)
        except Exception:
            pass
    except Exception as ex:
        print("WARN: pykrx 일봉 실패:", ex)
    return info

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()
    t = re.sub(r"\D", "", args.ticker)
    outdir = args.outdir or os.path.join(os.path.expanduser("~"), "Downloads", "krx_valuation", t)
    os.makedirs(outdir, exist_ok=True)

    # 1) 일봉 (pykrx 수정주가; 실패 시 Naver 3000일)
    px = pykrx_daily(t)
    daily = px["df"]
    if daily is None:
        nd = naver_chart(t, "day", 3000)
        if nd is not None:
            daily = nd
            px["price"] = float(nd["close"].iloc[-1])
            px["as_of"] = str(nd.index[-1].date())
    if daily is not None:
        daily.to_csv(os.path.join(outdir, "daily.csv"), encoding="utf-8-sig")

    # 2) 장기 월봉 (상풍생 중: Yahoo 과거 + Naver 120개월)
    yahoo_s, y_suffix = yahoo_monthly(t)
    naver_m = naver_chart(t, "month", 500)
    months, mon_src = merge_months(naver_m["close"] if naver_m is not None else None, yahoo_s)
    if months is not None:
        months.rename("close").to_frame().to_csv(os.path.join(outdir, "months.csv"), encoding="utf-8-sig")

    # 3) 재무
    sa = sa_financials(t)
    wise = wise_fetch(t)
    name = px["name"] or sa.get("sa_title") or t
    fin = {
        "ticker": t, "name": name,
        "as_of": px["as_of"], "price": px["price"],
        "monthly_source": mon_src, "yahoo_suffix": y_suffix,
        "daily_rows": 0 if daily is None else int(len(daily)),
        "monthly_rows": 0 if months is None else int(len(months)),
        "monthly_start": None if months is None else str(months.index.min().date()),
        "monthly_end": None if months is None else str(months.index.max().date()),
        "shares": sa.get("shares"), "net_cash": sa.get("net_cash"),
        "eps_annual": sa.get("eps_annual"), "eps_ttm": sa.get("eps_ttm"),
        "net_income": sa.get("net_income"), "net_income_ttm": sa.get("net_income_ttm"),
        "ocf": sa.get("ocf"), "ocf_ttm": sa.get("ocf_ttm"),
        "capex": sa.get("capex"), "capex_ttm": sa.get("capex_ttm"),
        "fcf": sa.get("fcf"), "fcf_ttm": sa.get("fcf_ttm"),
        "sa_stats": sa.get("sa_stats"),
        "wise_annual": wise["annual"], "wise_quarterly": wise["quarterly"],
        "warnings": sa.get("warnings", []),
    }
    if not wise["annual"]:
        fin["warnings"].append("와이즈리포트 커섬서스 없음(소형주 가능)")
    with open(os.path.join(outdir, "financials.json"), "w", encoding="utf-8") as f:
        json.dump(fin, f, ensure_ascii=False, indent=1)

    summary = {k: fin[k] for k in ("ticker", "name", "as_of", "price", "daily_rows", "monthly_rows",
                                    "monthly_start", "monthly_end", "monthly_source", "shares", "net_cash",
                                    "eps_annual", "eps_ttm", "fcf_ttm", "warnings")}
    summary["wise_annual_n"] = len(wise["annual"])
    summary["wise_quarterly_n"] = len(wise["quarterly"])
    print("FETCH_SUMMARY_JSON")
    print(json.dumps(summary, ensure_ascii=False))
    print("FETCH_DONE")

if __name__ == "__main__":
    main()
