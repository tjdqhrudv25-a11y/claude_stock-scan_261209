"""S&P500 / 나스닥 글로벌 셀렉트 일봉 데이터를 받아 data/sp500.json.gz, data/nasdaq_gs.json.gz 로 저장.
로컬 테스트: pip install yfinance pandas requests lxml && python fetch_data.py 100"""
import io, os, sys, time, json, gzip, datetime as dt, requests, pandas as pd, yfinance as yf

UA = {"User-Agent": "Mozilla/5.0"}
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None

html = requests.get("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies", headers=UA, timeout=60).text
sp = {s.replace(".", "-"): n for s, n in zip(*[pd.read_html(io.StringIO(html))[0][c] for c in ("Symbol", "Security")])}

txt = requests.get("https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt", headers=UA, timeout=60).text
nq = pd.read_csv(io.StringIO(txt), sep="|")
nq = nq[(nq["Market Category"] == "Q") & (nq["Test Issue"] == "N") & (nq["ETF"] == "N")]  # Q = Nasdaq Global Select
ng = {str(s).replace(".", "-"): n for s, n in zip(nq["Symbol"], nq["Security Name"])}

if LIMIT:
    sp = dict(list(sp.items())[:LIMIT]); ng = dict(list(ng.items())[:LIMIT])
allt = sorted(set(sp) | set(ng))
print(f"S&P500 {len(sp)} / 나스닥GS {len(ng)} / 합계(중복제외) {len(allt)}")

frames = {}
for i in range(0, len(allt), 100):
    b = allt[i:i + 100]
    for attempt in range(3):
        try:
            df = yf.download(b, period="2y", interval="1d", auto_adjust=True, group_by="ticker", threads=True, progress=False)
            break
        except Exception as e:
            print("재시도", attempt + 1, e); time.sleep(5 * (attempt + 1)); df = None
    if df is None: continue
    for t in b:
        try:
            d = df[t][["Open", "High", "Low", "Close"]].dropna()
            if len(d) >= 260: frames[t] = d
        except Exception:
            pass
    print(min(i + 100, len(allt)), "/", len(allt)); time.sleep(1)

if len(frames) < 0.7 * len(allt):   # 실패율이 높으면 기존 데이터를 유지하기 위해 종료
    sys.exit(f"다운로드 성공 {len(frames)}/{len(allt)} — 갱신 중단")

def save(names, path):
    fr = {t: frames[t] for t in names if t in frames}
    dates = max((d.index for d in fr.values()), key=len)
    out = {"updated": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
           "dates": [x.strftime("%Y-%m-%d") for x in dates], "tickers": {}}
    for t, d in fr.items():
        d = d.reindex(dates).ffill().dropna()
        f = lambda c: [round(float(v), 2) for v in d[c]]
        out["tickers"][t] = {"n": names[t], "o": f("Open"), "h": f("High"), "l": f("Low"), "c": f("Close")}
    with gzip.open(path, "wt", encoding="utf-8") as fp:
        json.dump(out, fp, separators=(",", ":"))
    print(path, len(out["tickers"]), "종목")

os.makedirs("data", exist_ok=True)
save(sp, "data/sp500.json.gz")
save(ng, "data/nasdaq_gs.json.gz")
