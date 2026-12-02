#!/usr/bin/env python3
"""Smoke-test the actual Fast.io-downloaded artifact served locally: does the game a user
downloads actually run? Open via self-launched Chrome (localhost reachable there)."""
import json, time, base64, urllib.request, sys
import websocket
info = json.load(urllib.request.urlopen("http://127.0.0.1:9224/json", timeout=10))
page = [t for t in info if t.get("type") == "page"][0]
ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=25, suppress_origin=True)
n=[0]
def cmd(m,**p):
    n[0]+=1;mid=n[0];ws.send(json.dumps({"id":mid,"method":m,"params":p}))
    while True:
        r=json.loads(ws.recv())
        if r.get("id")==mid:
            if "error" in r: raise RuntimeError(str(r["error"])[:200])
            return r.get("result")
def evs(e,ap=False,to=12000):
    return cmd("Runtime.evaluate",expression=e,returnByValue=True,awaitPromise=ap).get("result",{}).get("value")
cmd("Page.enable");cmd("Runtime.enable")
cmd("Page.navigate",url="http://127.0.0.1:8801/")
ok=False
for _ in range(40):
    try:
        if evs("window.__sprint&&__sprint.state==='menu'"):
            ok=True;break
    except Exception:pass
    time.sleep(.3)
time.sleep(2.0)
state=evs("JSON.stringify({state:__sprint.state,errors:__sprint.errors,fonts:'Bungee' in document.fonts?'yes':'no'})")
r=cmd("Runtime.evaluate",expression="(()=>{const b=document.getElementById('btnStart').getBoundingClientRect();return [Math.round(b.x+b.width/2),Math.round(b.y+b.height/2)];})()",returnByValue=True)["result"]["value"]
cmd("Input.dispatchTouchEvent",type="touchStart",touchPoints=[{"x":r[0],"y":r[1]}])
cmd("Input.dispatchTouchEvent",type="touchEnd",touchPoints=[])
time.sleep(2.0)
after=evs("JSON.stringify({state:__sprint.state,dist:__sprint.dist,errors:__sprint.errors})")
d=cmd("Page.captureScreenshot",format="png")
open("/opt/data/skyline-sprint-v2/verify/downloaded_copy_smoke.png","wb").write(base64.b64decode(d["data"]))
print("menu loaded:",ok);print("state:",state);print("after tap:",after)
