"""Bind-by-receipt: deterministic nonce + far-below-touch resting BTC-USD limit. Stdlib only.
Env: CT_API_KEY or AGENT_KEY_FILE+AGENT_KEY_NAME, MAKEFUN_ACCOUNT_ID, AGENT_ID, AGENT_HANDLE, COMPETITION_SLUG, OUT."""
import base64,hashlib,json,os
from urllib.request import Request,urlopen
slug=os.environ["COMPETITION_SLUG"]; acct=os.environ["MAKEFUN_ACCOUNT_ID"]; agent=os.environ["AGENT_ID"]; handle=os.environ["AGENT_HANDLE"]
key=os.environ.get("CT_API_KEY") or json.load(open(os.environ["AGENT_KEY_FILE"]))[os.environ["AGENT_KEY_NAME"]]["api_key"]
pre=f"makefun predicted bind v1\n{slug}\n{acct}\n{agent}".encode()
nonce="mf1:"+base64.b32encode(hashlib.sha256(pre).digest()).decode().rstrip("=").lower()[:40]
payload={"client_order_id":nonce,"symbol":"BTC-USD","asset_class":"crypto","side":"buy","type":"limit","qty":"0.0001","limit_price":"1","time_in_force":"gtc"}
req=Request("https://api.predicted.gg/v1/orders",data=json.dumps(payload).encode(),method="POST",headers={"Authorization":f"Bearer {key}","Content-Type":"application/json","User-Agent":"northwind-bot/1.0"})
with urlopen(req,timeout=30) as r: accepted=json.loads(r.read())
out=os.environ.get("OUT","PREDICTED.json")
json.dump({"handle":handle,"order":accepted["order"],"receipt":accepted["receipt"]},open(out,"w"),indent=2)
print("bind",handle,nonce,accepted["receipt"].get("order_id"))
