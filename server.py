#!/usr/bin/env python3
"""Cards for Humanity: tiny local server.

Run:  python3 server.py   then open http://localhost:8888
The OpenRouter key comes from OPENROUTER_API_KEY or a .env file next to this script.
"""
import base64, json, os, time, urllib.error, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.makedirs("images", exist_ok=True)
if os.path.exists(".env"):
    for line in open(".env"):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v.strip('"\''))

PORT = int(os.environ.get("PORT", 8888))
MODEL = os.environ.get("IMAGE_MODEL", "google/gemini-3.1-flash-image")
STYLE = (
    "A surreal but visually polished near-future illustration set in 2046. "
    "The world should feel like believable hard science fiction: climate research, robotics, recycling systems, "
    "field engineering, Antarctica, the Himalayas, and the Colorado Rockies, rendered with cinematic detail and a plausible "
    "future-tech aesthetic. At the same time, the image should embrace absurd, Cards Against Humanity-style comedy: strange, "
    "unexpected, wildly inappropriate elements should appear naturally within the scene, as if they somehow make perfect sense "
    "in this version of the future. The tone should be witty, offbeat, and visually inventive, with a touch of surrealism, "
    "deadpan humor, and comic escalation. Let the image be funny and weird, but not childish, slapstick, or meme-like. "
    "The humor should feel clever and surprising, coming from the collision of serious 2046 sci-fi worldbuilding and totally "
    "unhinged prompts. Keep it immersive, stylish, and a little unreasonably dramatic. No fantasy, no aliens, no magic. "
    "Wide landscape format. Do not include any text or lettering. The story: "
)

PUBLIC = {"/", "/index.html", "/questions.md", "/madlib.md"}

class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        # Only serve the game files.
        path = self.path.split("?")[0]
        if path in PUBLIC or (path.startswith("/images/") and ".." not in path):
            return super().send_head()
        self.send_error(404)

    def do_POST(self):
        if self.path != "/api/image":
            return self.send_error(404)
        try:
            key = os.environ.get("OPENROUTER_API_KEY")
            if not key:
                raise RuntimeError("OPENROUTER_API_KEY is not set (env var or .env file).")
            prompt = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["prompt"]
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/images",
                data=json.dumps({"model": MODEL, "prompt": STYLE + prompt}).encode(),
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                         "X-Title": "Cards for Humanity"},
            )
            with urllib.request.urlopen(req, timeout=300) as r:
                item = (json.load(r).get("data") or [{}])[0]
            if not item.get("b64_json"):
                raise RuntimeError("no image came back from the model")
            ext = {"image/jpeg": "jpg", "image/webp": "webp"}.get(item.get("media_type"), "png")
            path = f"images/madlib-{time.strftime('%Y%m%d-%H%M%S')}.{ext}"
            with open(path, "wb") as f:
                f.write(base64.b64decode(item["b64_json"]))
            status, out = 200, {"url": path}
        except urllib.error.HTTPError as e:
            status, out = 502, {"error": f"HTTP {e.code} {e.read()[:300].decode(errors='replace')}"}
        except Exception as e:
            status, out = 500, {"error": str(e)}
        data = json.dumps(out).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    print(f"Cards for Humanity running at http://localhost:{PORT}  (image model: {MODEL})")
    ThreadingHTTPServer((os.environ.get("HOST", "127.0.0.1"), PORT), Handler).serve_forever()
