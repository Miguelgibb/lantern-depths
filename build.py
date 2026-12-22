#!/usr/bin/env python3
"""Turns game/index.html into the website (site/play) and the Android app (site/LanternDepths.apk).

  python3 build.py web                 only the website
  python3 build.py all                 website and app

The app needs ANDROID_JAR, BUILD_TOOLS, KEYSTORE and KEYSTORE_PASS in the environment.
Keep the keystore out of this repository. Updates must be signed with the same one, or phones refuse them.
"""
import hashlib, os, pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).parent.resolve()
VERSION = (ROOT / "VERSION").read_text().strip()          # for example 1.0.0
CODE = sum(int(n) * m for n, m in zip(VERSION.split("."), (10000, 100, 1)))

def game(web):
    s = (ROOT / "game/index.html").read_text()
    s, n = re.subn(r'<link [^>]*(?:fonts\.googleapis\.com|fonts\.gstatic\.com)[^>]*>\n?', "", s); assert n == 3, n
    s, n = re.subn(r'<meta name="claude:search"[^>]*>\n?', "", s); assert n == 1, n
    font = "<style>@font-face{font-family:'Press Start 2P';src:url(font.woff2) format('woff2');font-display:block}</style>\n"
    head = font
    if web:
        head += ('<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-180.png">\n'
                 '<meta name="theme-color" content="#120c07">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
                 '<meta name="apple-mobile-web-app-title" content="Lantern Depths">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n')
        s = s.replace("</body>", "<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});</script>\n</body>")
    i = s.index("<style>"); s = s[:i] + head + s[i:]
    assert "https://" not in s, "the game must not load anything from outside"
    return s

def web():
    play = ROOT / "site/play"
    (play / "index.html").write_text(game(True))
    sw = (ROOT / "sw.template.js").read_text()
    files = ["index.html", "font.woff2", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "icon-mask.png"]
    h = hashlib.sha256(b"".join((play / f).read_bytes() for f in files) + sw.encode()).hexdigest()[:10]
    (play / "sw.js").write_text(sw.replace("__HASH__", h))

def apk():
    bt, jar = pathlib.Path(os.environ["BUILD_TOOLS"]), os.environ["ANDROID_JAR"]
    b = ROOT / "build"; shutil.rmtree(b, ignore_errors=True); (b / "assets").mkdir(parents=True)
    (b / "assets/index.html").write_text(game(False)); shutil.copy(ROOT / "site/play/font.woff2", b / "assets"); shutil.copy(ROOT / "site/play/FONT-LICENSE.txt", b / "assets")
    run = lambda *a: subprocess.run([str(x) for x in a], check=True)
    run(bt / "aapt2", "compile", "--dir", ROOT / "android/res", "-o", b / "res.zip")
    run(bt / "aapt2", "link", "-o", b / "raw.apk", "-I", jar, "--manifest", ROOT / "android/AndroidManifest.xml", "-A", b / "assets",
        "--min-sdk-version", "24", "--target-sdk-version", "35", "--version-code", CODE, "--version-name", VERSION, b / "res.zip")
    run("javac", "-nowarn", "-source", "8", "-target", "8", "-classpath", jar, "-d", b / "classes", *(ROOT / "android/java").rglob("*.java"))
    run(bt / "d8", "--release", "--min-api", "24", "--lib", jar, "--output", b, *(b / "classes").rglob("*.class"))
    subprocess.run(["zip", "-q", "raw.apk", "classes.dex"], cwd=b, check=True)
    run(bt / "zipalign", "-f", "4", b / "raw.apk", b / "aligned.apk")
    run(bt / "apksigner", "sign", "--ks", os.environ["KEYSTORE"], "--ks-pass", "env:KEYSTORE_PASS", "--out", b / "LanternDepths.apk", b / "aligned.apk")
    shutil.copy(b / "LanternDepths.apk", ROOT / "site/LanternDepths.apk")

web()
if sys.argv[1:] == ["all"]: apk()
print("built", VERSION, CODE)
