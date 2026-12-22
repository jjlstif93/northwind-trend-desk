"""Pure strategy logic: trend score, capped targets, risk guards. No I/O."""
import math, re
TAG_RE=re.compile(r"^mf1\.[0-9a-f]{8}\.[0-9]+$")
def ema(values, span):
    if not values: return 0.0
    k=2.0/(span+1); out=values[0]
    for v in values[1:]: out=v*k+out*(1-k)
    return out
def trend_score(closes):
    """Positive when fast EMA and 24h momentum agree upward. Bounded ~[-1,1]."""
    if len(closes)<50 or closes[-1]<=0: return 0.0
    fast,slow=ema(closes[-60:],12),ema(closes[-120:],48)
    mom=closes[-1]/closes[-min(len(closes),288)]-1.0
    gap=(fast-slow)/slow if slow>0 else 0.0
    raw=gap*18.0+mom*2.5
    return max(-1.0,min(1.0,raw))
def target_weights(scores, max_total=0.30, max_per=0.12):
    pos={s:max(0.0,v) for s,v in scores.items()}
    total=sum(pos.values())
    if total<=0: return {s:0.0 for s in scores}
    w={s:min(max_per, max_total*v/total) for s,v in pos.items()}
    # redistribute cap slack once, keeping total cap hard
    slack=max_total-sum(w.values())
    for s in sorted(w, key=lambda x:-pos[x]):
        if slack<=0: break
        add=min(max_per-w[s], slack*pos[s]/total)
        w[s]+=add; slack-=add
    return w
def guard_scale(equity, peak, start=100000.0):
    """1 = trade, 0 = flatten+halt. Tightens give-back after profit."""
    if equity<=0 or peak<=0: return 0.0
    dd=(peak-equity)/peak
    profit=(peak-start)/start
    limit=0.0045 if profit<=0.001 else max(0.0015, profit*0.45)
    return 0.0 if dd>=limit else 1.0
def make_tag(commit8, n):
    if not re.fullmatch(r"[0-9a-f]{8}", commit8 or ""): raise ValueError("bad commit8")
    if n<1: raise ValueError("bad n")
    return f"mf1.{commit8}.{n}"
def purity_ok(asset_class, symbol, allowed):
    return symbol in allowed and asset_class in ("crypto","stock")
