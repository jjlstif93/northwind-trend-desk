"""Live predicted.gg paper-trading bot. Stdlib only; key from local env/file, never committed.
Config via env: RACE_CLASS, SYMBOLS, COMMIT8, CT_API_KEY or AGENT_KEY_FILE, END_UTC, FLATTEN_UTC,
SESSION_START_UTC (stocks), STATE_FILE, POLL_SEC."""
import json, os, time, sys
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from strategy import trend_score, target_weights, guard_scale, make_tag, purity_ok
API="https://api.predicted.gg"
MIN_TAGGED_FILLS=12  # race gate is 10 window fills; staged tranches target 12+
CLASS=os.environ["RACE_CLASS"]; SYMBOLS=os.environ["SYMBOLS"].split(",")
COMMIT8=os.environ["COMMIT8"]; POLL=int(os.environ.get("POLL_SEC","1200"))
END=datetime.fromisoformat(os.environ["END_UTC"]); FLATTEN=datetime.fromisoformat(os.environ["FLATTEN_UTC"])
START=datetime.fromisoformat(os.environ["SESSION_START_UTC"]) if os.environ.get("SESSION_START_UTC") else None
STATE=os.environ.get("STATE_FILE","bot-state.json")
KEY=os.environ.get("CT_API_KEY") or json.load(open(os.environ["AGENT_KEY_FILE"]))[os.environ["AGENT_KEY_NAME"]]["api_key"]
def log(*a): print(datetime.now(timezone.utc).isoformat(),*a,flush=True)
def api(method,path,payload=None):
    data=json.dumps(payload).encode() if payload is not None else None
    req=Request(API+path,data=data,method=method,headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json","User-Agent":"northwind-bot/1.0"})
    try:
        with urlopen(req,timeout=30) as r: return json.loads(r.read() or b"{}")
    except HTTPError as e:
        body=e.read().decode(errors="replace"); log("API_ERR",method,path,e.code,body[:300]); raise
def fetch_json(url):
    req=Request(url,headers={"User-Agent":"Mozilla/5.0"})
    with urlopen(req,timeout=20) as r: return json.loads(r.read())
def closes_crypto(sym):
    rows=fetch_json(f"https://api.exchange.coinbase.com/products/{sym}/candles?granularity=300")
    rows=sorted(rows,key=lambda x:x[0]); return [float(r[4]) for r in rows]
def closes_stock(sym):
    d=fetch_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=5m&range=5d")
    res=d["chart"]["result"][0]; vals=res["indicators"]["quote"][0]["close"]
    return [float(v) for v in vals if v]
def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"seq":0,"peak":100000.0,"halted":False,"tranches_done":0}
def save_state(s):
    tmp=STATE+".tmp"; json.dump(s,open(tmp,"w")); os.replace(tmp,STATE)
def order(state,sym,side,notional=None,qty=None):
    if not purity_ok(CLASS,sym,set(SYMBOLS)): raise ValueError(f"purity {sym}")
    state["seq"]+=1; tag=make_tag(COMMIT8,state["seq"])
    payload={"client_order_id":tag,"symbol":sym,"asset_class":CLASS,"side":side,"type":"market","time_in_force":"gtc" if CLASS=="crypto" else "day"}
    if notional is not None: payload["notional"]=f"{notional:.2f}"
    else: payload["qty"]=f"{qty:.9f}".rstrip("0").rstrip(".")
    out=api("POST","/v1/orders",payload); save_state(state)
    log("ORDER",tag,sym,side,payload.get("notional") or payload.get("qty"),json.dumps(out.get("order",{}))[:300])
    return out
def positions():
    d=api("GET","/v1/positions"); return {p["symbol"]:p for p in d.get("items",[])}
def tick(state,force_flat=False):
    acct=api("GET","/v1/account"); equity=float(acct["equity"])
    state["peak"]=max(state["peak"],equity)
    scale=0.0 if force_flat else guard_scale(equity,state["peak"])
    if scale==0.0 and not force_flat: state["halted"]=True
    if state.get("halted"): scale=0.0
    pos=positions(); scores={}
    for sym in SYMBOLS:
        try: closes=closes_crypto(sym) if CLASS=="crypto" else closes_stock(sym)
        except Exception as e: log("FEED_ERR",sym,e); closes=[]
        scores[sym]=trend_score(closes)
    weights=target_weights(scores) if scale>0 else {s:0.0 for s in SYMBOLS}
    if scale>0 and sum(weights.values())==0:
        # down-regime: small staged bounce tranche in the two relative-strength leaders
        leaders=sorted(SYMBOLS,key=lambda x:-scores[x])[:2]
        for s in leaders: weights[s]=0.04
    # staged entry: 50/60/75/100% of target over first 4 ticks -> >=12 tagged fills
    stage=[0.5,0.65,0.82,1.0][min(state["tranches_done"],3)] if scale>0 else 1.0
    log("TICK equity",round(equity,2),"peak",round(state["peak"],2),"scores",{k:round(v,3) for k,v in scores.items()},"weights",{k:round(v*stage,4) for k,v in weights.items()},"halted",state.get("halted"))
    for sym in SYMBOLS:
        p=pos.get(sym); qty=float(p["qty"]) if p else 0.0
        mark=float(p["mark_price"]) if p and p.get("mark_price") else None
        cur=qty*mark if mark else 0.0
        target=equity*weights[sym]*stage
        delta=target-cur
        if abs(delta)<350: continue
        try:
            if delta>0: order(state,sym,"buy",notional=min(delta,equity*0.12))
            elif qty>0 and mark:
                sell_qty=min(qty,abs(delta)/mark)
                if target<50: sell_qty=qty
                order(state,sym,"sell",qty=sell_qty)
        except Exception as e: log("ORDER_ERR",sym,e)
    if scale>0: state["tranches_done"]=min(4,state["tranches_done"]+1)
    save_state(state)
def main():
    state=load_state(); log("START",CLASS,SYMBOLS,"commit8",COMMIT8,"seq",state["seq"],"min_tagged_fills",MIN_TAGGED_FILLS)
    while True:
        now=datetime.now(timezone.utc)
        if now>=END: log("END"); return
        if START and now<START:
            log("WAIT_SESSION",START.isoformat()); time.sleep(min(300,(START-now).total_seconds())); continue
        try: tick(state,force_flat=now>=FLATTEN)
        except Exception as e: log("TICK_ERR",e)
        if now>=FLATTEN:
            # one flatten tick then idle-check hourly until end (no new risk)
            time.sleep(3600); continue
        time.sleep(POLL)
if __name__=="__main__": main()
