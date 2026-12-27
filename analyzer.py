import hashlib, os, re, zipfile

RISKY = {
    "READ_SMS": (3, "Can read SMS / OTP"), "RECEIVE_SMS": (3, "Can intercept incoming SMS / OTP"),
    "SEND_SMS": (2, "Can send SMS"), "BIND_ACCESSIBILITY_SERVICE": (4, "Can read and control the screen"),
    "SYSTEM_ALERT_WINDOW": (2, "Can draw over other apps"), "REQUEST_INSTALL_PACKAGES": (2, "Can request app installs"),
    "READ_CONTACTS": (1, "Can read contacts"), "READ_CALL_LOG": (2, "Can read call history"),
    "CALL_PHONE": (1, "Can place calls"), "RECORD_AUDIO": (1, "Can record audio"),
}
LINK = re.compile(rb"https?://[A-Za-z0-9._~:/?#@!&=%+\-]{4,200}")

def analyze(path):
    from androguard.core.apk import APK
    from lxml import etree
    apk = APK(path)
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            sha.update(chunk)
    perms = {p.split(".")[-1] for p in apk.get_permissions()}
    if b"BIND_ACCESSIBILITY_SERVICE" in etree.tostring(apk.get_android_manifest_xml()):
        perms.add("BIND_ACCESSIBILITY_SERVICE")
    risky = [(p, *RISKY[p]) for p in sorted(perms) if p in RISKY]
    links = set()
    with zipfile.ZipFile(path) as z:
        for i in z.infolist():
            if i.file_size < 30_000_000:
                links.update(m.decode("ascii", "ignore") for m in LINK.findall(z.read(i)))
    links = sorted(l for l in links if "schemas.android.com" not in l)
    telegram = any("api.telegram.org" in l for l in links)
    score = sum(r[1] for r in risky) + (4 if telegram else 0)
    return {
        "info": [("File", os.path.basename(path)), ("App name", apk.get_app_name()),
                 ("Package", apk.get_package()), ("Version", apk.get_androidversion_name()),
                 ("Size", f"{os.path.getsize(path)/1048576:.2f} MB"), ("SHA-256", sha.hexdigest()),
                 ("Telegram API", "Found" if telegram else "Not found")],
        "sha": sha.hexdigest(), "score": score,
        "level": "HIGH" if score >= 8 else "MEDIUM" if score >= 4 else "LOW",
        "certs": [f"{c.subject.human_friendly} | {c.sha256_fingerprint}" for c in apk.get_certificates()],
        "risky": risky + ([("Telegram API link", 4, "Data may be sent to Telegram")] if telegram else []),
        "links": links[:300],
    }
