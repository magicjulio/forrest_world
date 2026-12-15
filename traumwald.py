"""Lokaler Start mit python3 traumwald.py"""
import json
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def revision(path):
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return f"{stat.st_mtime_ns}-{stat.st_size}"


class Forest(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(ROOT))

    def send_head(self):
        path = urlsplit(self.path).path
        if path in {"/Modelle/", "/modelle.json"}:
            files = sorted(f for f in (ROOT / 'Modelle').glob('*.glb') if f.is_file())
            if path == "/modelle.json" or urlsplit(self.path).query == "stand=1":
                default = "Plants_of_Julius.csv" if (ROOT / "Plants_of_Julius.csv").is_file() else "Wald.csv"
                data = json.dumps({
                    "models": {f.stem: revision(f) for f in files},
                    "default": default,
                    "csv": revision(ROOT / default),
                    "sizes": revision(ROOT / "tree_sizes.json"),
                }).encode()
            else:
                data = json.dumps([f.stem for f in files]).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command == "GET":
                self.wfile.write(data)
            return
        if path == "/":
            self.path = "/index.html"
        file = Path(self.translate_path(self.path)).resolve()
        if not file.is_relative_to(ROOT) or not file.is_file():
            return self.send_error(404)
        key = file.relative_to(ROOT).as_posix()
        if not (key in {"index.html", "pflanzen.json", "tree_sizes.json", "Plants_of_Julius.csv", "Wald.csv"}
                or key.startswith("wald/")
                or key.startswith("Modelle/") and key.endswith(".glb")
                or key.startswith("forest_pflanzen/pattern/") and key.endswith(".webp")):
            return self.send_error(404)
        return super().send_head()


if __name__ == "__main__":
    import sys
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8941), Forest)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Forest)
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Traumwald · {url} · Beenden mit Strg+C", flush=True)
    with server:
        if "--no-browser" not in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
