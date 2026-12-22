import random
from strategy import *
def test_tag():
    assert TAG_RE.match(make_tag("0123abcd",7))
    for bad in ["xyz","0123ABCD"]:
        try: make_tag(bad,1); assert False
        except ValueError: pass
def test_purity():
    assert purity_ok("crypto","BTC-USD",{"BTC-USD"})
    assert not purity_ok("crypto","SPY",{"BTC-USD"})
def test_caps_property():
    rng=random.Random(42)
    for _ in range(2000):
        scores={f"S{i}":rng.uniform(-1,1) for i in range(6)}
        w=target_weights(scores)
        assert sum(w.values())<=0.300001, w
        assert all(0<=v<=0.120001 for v in w.values())
def test_guard():
    assert guard_scale(100000,100000)==1.0
    assert guard_scale(99500,100000)==0.0
    assert guard_scale(100100,100400)==0.0  # profit give-back guard
def test_trend():
    up=[100+i*0.1 for i in range(300)]; down=list(reversed(up))
    assert trend_score(up)>0 and trend_score(down)<0
if __name__=="__main__":
    test_tag();test_purity();test_caps_property();test_guard();test_trend();print("ALL TESTS PASS")
