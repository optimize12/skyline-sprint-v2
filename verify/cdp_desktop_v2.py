#!/usr/bin/env python3
"""Skyline Sprint v2 — desktop-viewport (1280x800) keyboard pass on self-launched Chrome."""
import json, time, base64, urllib.request, sys
import websocket

URL = "https://optimize12.github.io/skyline-sprint-v2/"
OUT = "/opt/data/skyline-sprint-v2/verify"
NFAIL = [0]; ok = lambda c: "PASS" if c else "FAIL"
def check(name, res, detail=""):
    cond = bool(res.get("met")) if isinstance(res, dict) else bool(res)
    if not cond: NFAIL[0] += 1
    print(name + ":", ok(cond), detail)

info = json.load(urllib.request.urlopen("http://127.0.0.1:9225/json", timeout=10))
page = [t for t in info if t.get("type") == "page"][0]
ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
_n = [0]
def cmd(method, **p):
    _n[0] += 1; mid = _n[0]
    ws.send(json.dumps({"id": mid, "method": method, "params": p}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == mid:
            if "error" in m: raise RuntimeError(m["error"])
            return m.get("result")
def evs(expr, await_promise=False, timeout_ms=10000):
    r = cmd("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=await_promise)
    return r.get("result", {}).get("value")
def J(expr):
    v = evs("JSON.stringify(" + expr + ")")
    return v if v is None else json.loads(v)
def wait_page(pred, timeout=20000):
    expr = ("(async()=>{const t0=performance.now();let v=null;"
            "while(performance.now()-t0<%d){try{v={state:__sprint.state,lane:__sprint.lane,x:+__sprint.x.toFixed(2),dist:+__sprint.dist.toFixed(1),energy:__sprint.energy,speed:__sprint.speed};"
            "if(%s){v.met=true;return JSON.stringify(v);}}catch(e){v={err:String(e).slice(0,80)}}"
            "await new Promise(r=>requestAnimationFrame(r));}v.met=false;return JSON.stringify(v);})()") % (timeout, pred)
    raw = evs(expr, await_promise=True, timeout_ms=timeout + 3000)
    return json.loads(raw) if isinstance(raw, str) else raw
def key(code, vk, down):
    cmd("Input.dispatchKeyEvent", type=("rawKeyDown" if down else "keyUp"),
        windowsVirtualKeyCode=vk, code=code, key=({"ArrowRight":"ArrowRight","ArrowLeft":"ArrowLeft","Space":" ","KeyP":"p","KeyR":"r","KeyM":"m"})[code])
def tap_key(code, vk):
    key(code, vk, True); time.sleep(.04); key(code, vk, False)

cmd("Page.enable"); cmd("Runtime.enable")
cmd("Page.navigate", url=URL)
g = wait_page("__sprint && __sprint.state==='menu'", 20000); check("LOAD menu", g)
geo = J("({vw:innerWidth,vh:innerHeight,portrait:innerHeight>innerWidth})")
check("DESKTOP VIEWPORT 1280x800", geo.get("vw")==1280 and geo.get("vh")==800 and not geo.get("portrait"), str(geo))

tap_key("Space", 32)
s = wait_page("__sprint.state==='playing'"); check("SPACE START", s)
s = wait_page("__sprint.dist>1", 12000); check("WORLD MOVES (rAF)", s, str(s))

tap_key("ArrowRight", 39)
s = wait_page("__sprint.lane===2 && Math.abs(__sprint.x-2.2)<0.15"); check("RIGHT x2 -> LANE 2", s)
tap_key("ArrowLeft", 37)
s = wait_page("__sprint.lane===1 && Math.abs(__sprint.x)<0.15"); check("LEFT -> LANE 1", s)

e0 = J("__sprint.energy")
s = wait_page("__sprint.qa.hazards(-60).length===0", 20000); print("runway clean:", ok(s.get("met")))
evs("__sprint.qa.ring(1,-6)")
s = wait_page("__sprint.energy==%d" % (e0 + 1), 15000)
check("RING PICKUP +1", s, f"{e0}->")

s0 = J("__sprint.speed")
s = wait_page("__sprint.speed>%f" % (s0 + 0.3), 25000)
check("SPEED RAMPS", s, f"{s0}->")

r = runway = wait_page("__sprint.qa.hazards(-60).length===0", 25000)
lp = J("__sprint.lane")
evs("__sprint.qa.barrier(%d,-12)" % int(lp))
s = wait_page("__sprint.state==='over'", 45000)
check("COLLISION -> OVER (deterministic)", s, f"lane={lp}")
s = wait_page("getComputedStyle(document.getElementById('over')).visibility==='visible'", 8000)
check("OVERLAY VISIBLE", s)
b1 = J("__sprint.best"); ls = J("localStorage.getItem('skylinesprint.v2.best')")
check("BEST PERSISTED", b1 and b1 > 0 and ls == str(b1), f"best={b1} ls={ls}")

time.sleep(1.0)
tap_key("Space", 32)
s = wait_page("__sprint.state==='playing' && __sprint.dist<6", 12000)
check("SPACE RESTART", s)
tap_key("KeyP", 80)
s = wait_page("__sprint.state==='paused' && getComputedStyle(document.getElementById('paused')).visibility==='visible'")
check("P -> PAUSED + CARD", s)
tap_key("Space", 32)
s = wait_page("__sprint.state==='playing'")
check("SPACE RESUMES", s)
tap_key("KeyM", 80)
m1 = J("localStorage.getItem('skylinesprint.v2.muted')")
tap_key("KeyM", 80)
m2 = J("localStorage.getItem('skylinesprint.v2.muted')")
check("M TOGGLES MUTE PERSIST", m1 == "1" and m2 == "0", f"{m1}->{m2}")

fit = J("(()=>{const r=document.getElementById('scoreChip').getBoundingClientRect();const h=document.getElementById('speedPill').getBoundingClientRect();return {chip:[Math.round(r.x),Math.round(r.y),Math.round(r.width)],pill:[Math.round(h.x),Math.round(h.y),Math.round(h.width)],sw:document.documentElement.scrollWidth};})()")
check("HUD FITS 1280x800", fit.get("sw", 9999) <= 1280, str(fit))
d = Page_shot = cmd("Page.captureScreenshot", format="png")
open(f"{OUT}/desktop_1280.png","wb").write(base64.b64decode(d["data"]))
time.sleep(1.0)
errs = J("__sprint.errors")
check("ERRORS EMPTY", not errs, str(errs))
json.dump({"fails": NFAIL[0]}, open(f"{OUT}/results_desktop.json","w"))
print("=== %d FAILURES ===" % NFAIL[0]); sys.exit(1 if NFAIL[0] else 0)
