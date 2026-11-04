"""Send a signal card (PNG + caption) to Telegram.

Usage:
  python3 tools/telegram_send.py signals/cards/2026-11-04-london.json [--dry-run]

Reads the card spec JSON (same format as tools/signal_card.py) and the PNG
next to it (same name, .png). Needs env TELEGRAM_BOT_TOKEN and
TELEGRAM_CHAT_ID (unless --dry-run, which only prints the caption).
Stdlib only, so it runs on a bare GitHub Actions runner.
"""
import json, os, sys, uuid, urllib.request, urllib.error

PIP = 0.10
CAPTION_LIMIT = 1024  # Telegram sendPhoto caption limit


def pips(a, b):
    return round(abs(a - b) / PIP)


def caption(s):
    out = [s["title"], f'{s["time"]} | harga {s["price"]:.1f} | s/d {s["valid_until"]}', ""]
    if not s.get("signals"):
        out.append("NO TRADE: tidak ada setup valid.")
    for i, g in enumerate(s.get("signals", []), 1):
        z0, z1 = sorted(g["zone"])
        out.append(f'{i}. {g["side"].upper()} {g.get("type", "")}'.rstrip())
        out.append(f'Entry: {z0:.0f}-{z1:.0f} (~{g["entry"]:.0f})')
        for k, tp in enumerate(g["tp"], 1):
            out.append(f'TP{k}: {tp:.0f} (+{pips(tp, g["entry"])} pips)')
        out.append(f'SL: {g["sl"]:.0f} (-{pips(g["sl"], g["entry"])} pips)')
        out.append(f'Lot {g.get("lot", "-")} | skor {g.get("score", "-")}')
        out.append(f'Trigger: {g.get("trigger", "-")}')
        out.append("")
    out.append("Sinyal saja, eksekusi manual. Bukan saran finansial.")
    text = "\n".join(out)
    return text if len(text) <= CAPTION_LIMIT else text[: CAPTION_LIMIT - 3] + "..."


def send_photo(token, chat_id, png_path, text):
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in (("chat_id", str(chat_id)), ("caption", text)):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    with open(png_path, "rb") as f:
        img = f.read()
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="{os.path.basename(png_path)}"\r\n'
        f"Content-Type: image/png\r\n\r\n".encode() + img + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendPhoto",
        data=b"".join(parts),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = json.load(r)
    except urllib.error.HTTPError as e:
        body = json.loads(e.read() or b"{}")
    if not body.get("ok"):
        # never echo the token; Telegram's description is safe to print
        sys.exit(f"Telegram error: {body.get('description', 'unknown')}")
    print(f"sent {png_path} -> chat {chat_id}")


def main(argv):
    spec_path = argv[1]
    dry = "--dry-run" in argv
    s = json.load(open(spec_path))
    png = os.path.splitext(spec_path)[0] + ".png"
    text = caption(s)
    if dry:
        print(text)
        print(f"\n[dry-run] png: {png} exists={os.path.exists(png)} caption_len={len(text)}")
        return
    if not os.path.exists(png):
        sys.exit(f"missing card image: {png}")
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        sys.exit("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set")
    for c in chat.split(","):
        send_photo(token, c.strip(), png, text)


if __name__ == "__main__":
    main(sys.argv)
