"""Exercise the packaged Coffee Doctor server with generated local images."""

import argparse
import io
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

import onnxruntime as ort
from PIL import Image


CLASSES = ("Healthy", "Miner", "Rust", "Cercospora", "Phoma")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def picture(kind, size=(110, 64)):
    buf = io.BytesIO()
    Image.new("RGB", size, (96, 132, 74)).save(buf, format=kind)
    return buf.getvalue()


def smoke(app, port):
    require("CPUExecutionProvider" in ort.get_available_providers()
            and "CUDAExecutionProvider" not in ort.get_available_providers(),
            "An ONNX Runtime CPU installation is required.")
    launch = [sys.executable, "-B", str(app / "app.py")]
    cli = subprocess.run(launch + ["--self-test", "--enable-experimental-severity"],
                         cwd=app, check=True, capture_output=True, text=True, timeout=25)
    server = subprocess.Popen(launch + ["--port", str(port)], cwd=app,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    endpoints = []
    scores = {}
    try:
        announcement = server.stdout.readline()
        match = re.search(r"http://127\.0\.0\.1:([0-9]+)/", announcement)
        require(match and int(match[1]) != 0, "The startup message did not contain a usable local port.")
        base = match[0].rstrip("/")
        opener = build_opener(ProxyHandler({}))

        def request(path, payload=None, status=200):
            action = Request(base + path, data=payload,
                             headers={"Content-Type": "application/octet-stream"} if payload is not None else {})
            try:
                result = opener.open(action, timeout=10)
            except HTTPError as error:
                result = error
            with result:
                body = result.read()
                require(result.code == status, f"{path} returned {result.code}, expected {status}.")
                require(result.headers.get("X-Content-Type-Options") == "nosniff", "Missing response guard.")
                endpoints.append([path, status])
                return body

        for route, marker in (("/", b"Coffee leaf"), ("/research.html", b"Macro-F1"),
                              ("/favicon.png", b"\x89PNG"), ("/coffee-doctor-logo.webp", b"RIFF"),
                              ("/app.js", b"runAnalysis"), ("/app.css", b"color")):
            require(marker in request(route), f"Invalid resource at {route}.")
        for fmt in ("PNG", "JPEG", "WEBP"):
            result = json.loads(request("/api/predict", picture(fmt)))
            require(tuple(result["scores"]) == CLASSES and result["label"] in CLASSES and
                    all(0 <= value <= 1 for value in result["scores"].values()) and
                    math.isclose(sum(result["scores"].values()), 1.0, abs_tol=1e-9) and
                    result["score"] == max(result["scores"].values()) == result["scores"][result["label"]] and
                    result["severity_available"] is False, f"Invalid prediction contract for {fmt}.")
            scores[fmt] = result
        request("/api/severity", picture("PNG"), 409)
        for invalid in (b"", b"unrecognized image", picture("PNG", size=(31, 32)), picture("GIF")):
            request("/api/predict", invalid, 400)
        request("/missing", status=404)
    finally:
        server.terminate()
        server.communicate(timeout=10)
    return {"status": "PASS", "providers": ort.get_available_providers(),
            "self_test": cli.stdout.strip().splitlines(), "http_checks": endpoints, "predictions": scores}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("app", type=Path)
    cli.add_argument("--port", type=int, default=0)
    args = cli.parse_args()
    print(json.dumps(smoke(args.app.resolve(), args.port), indent=2))
