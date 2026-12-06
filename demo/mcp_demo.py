"""Layered MCP demo: spawn `layered-mcp` over stdio and speak raw JSON-RPC to it.

Every request and response line is printed as sent/received (tools/list is shortened to
the tool names, base64 image payloads are elided), so the log is the real exchange.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

DEMO = Path(__file__).resolve().parent
OUT = DEMO / "out"
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
env = dict(os.environ, PEDIT_HOME=str(OUT / "home"))  # keep settings/memory out of ~

# input image, generated here: a cobalt-to-ink gradient with a sand disc (no third-party media)
src = OUT / "input.png"
im = Image.new("RGB", (640, 400))
for x in range(640):
    t = x / 639
    ImageDraw.Draw(im).line([(x, 0), (x, 399)], fill=(int(37 * (1 - t) + 11 * t), int(99 * (1 - t) + 11 * t), int(255 * (1 - t) + 15 * t)))
ImageDraw.Draw(im).ellipse([220, 100, 420, 300], fill=(243, 239, 230))
im.save(src)

exe = shutil.which("layered-mcp") or sys.exit("layered-mcp not on PATH")
print(f"$ {exe}   (stdio)")
p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
nid = 0

def shorten(obj):
    if isinstance(obj, dict):
        return {k: ("<base64 %d chars>" % len(v) if k == "data" and isinstance(v, str) and len(v) > 200 else shorten(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [shorten(v) for v in obj]
    return obj

def send(method, params=None, notify=False):
    global nid
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None: msg["params"] = params
    if not notify:
        nid += 1; msg["id"] = nid
    line = json.dumps(msg)
    print("--> " + line)
    p.stdin.write(line + "\n"); p.stdin.flush()
    if notify: return None
    while True:
        resp = json.loads(p.stdout.readline())
        if resp.get("id") == nid: break
        print("<-- (notification) " + json.dumps(resp)[:300])
    if method == "tools/list":
        tools = resp["result"]["tools"]
        print("<-- " + json.dumps({"id": nid, "result": {"tools (%d)" % len(tools): [t["name"] for t in tools]}}))
    else:
        print("<-- " + json.dumps(shorten(resp)))
    return resp

def result(resp):
    r = resp["result"]
    if r.get("isError"): raise SystemExit("tool error: " + json.dumps(r))
    sc = r.get("structuredContent")
    if sc is not None: return sc.get("result", sc) if isinstance(sc, dict) and set(sc) == {"result"} else sc
    return json.loads(r["content"][0]["text"])

def call(_tool, **args):
    print(f"\n# tools/call {_tool}")
    return result(send("tools/call", {"name": _tool, "arguments": args}))

init = send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "7eightmade-demo", "version": "0"}})
print("# serverInfo:", json.dumps(init["result"]["serverInfo"]))
send("notifications/initialized", notify=True)
send("tools/list", {})
doc = call("project_create", path=str(OUT / "demo.json"), name="layered-demo", width=640, height=400, background="#0B0B0F")
img = call("add_image", path=str(src), name="gradient", fit="contain")
layer = img.get("id") or img.get("layer") or img.get("layer_id")
print("# image layer id:", layer)
call("set_mask", layer=layer, kind="ellipse", box=[120, 40, 400, 320], feather=24)
call("add_text", text="Layered", size=56, color="#2563FF", bold=True, name="title")
call("project_info", detail="normal")
call("export_image", path=str(OUT / "layered_demo.png"))
p.stdin.close(); p.wait(timeout=20)
print(f"\n# server exited {p.returncode}; wrote {OUT / 'layered_demo.png'} ({(OUT / 'layered_demo.png').stat().st_size} bytes)")
