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
        if r.get("id")==mid: return r.get("result")
def evs(e,ap=False):
    return cmd("Runtime.evaluate",expression=e,returnByValue=True,awaitPromise=ap).get("result",{}).get("value")
cmd("Page.enable");cmd("Runtime.enable")
cmd("Page.navigate",url="https://optimize12.github.io/skyline-sprint-v2/")
for _ in range(40):
    try:
        if evs("window.__sprint&&__sprint.state==='menu'"):break
    except:pass
    time.sleep(.3)
time.sleep(1.5)
r=cmd("Runtime.evaluate",expression="(()=>{const b=document.getElementById('btnStart').getBoundingClientRect();return [Math.round(b.x+b.width/2),Math.round(b.y+b.height/2)];})()",returnByValue=True)["result"]["value"]
cx,cy=r
cmd("Input.dispatchTouchEvent",type="touchStart",touchPoints=[{"x":cx,"y":cy}])
cmd("Input.dispatchTouchEvent",type="touchEnd",touchPoints=[])
time.sleep(2.2)
d=cmd("Page.captureScreenshot",format="png")
open("/opt/data/skyline-sprint-v2/verify/playing_mobile.png","wb").write(base64.b64decode(d["data"]))
print("playing shot saved;", evs("JSON.stringify({state:__sprint.state,dist:__sprint.dist})"))
