# trading-gold

Sinyal harian XAUUSD (Exness cent, XAUUSDc) dari skill `/trading-gold`.

- `skills/trading-gold/SKILL.md`: isi skill.
- `signals/YYYY-MM-DD.md`: sinyal sesi London (run 13:47 WIB).
- `signals/YYYY-MM-DD-ny.md`: sinyal sesi New York (run 19:41 WIB).
- `signals/journal.csv`: jurnal semua sinyal + status (open / tp / sl / batal / tidak tersentuh).
- `analysis/`: analisa manual sebelumnya.

Sinyal saja. Tidak ada order yang dibuka otomatis.

## Bot Telegram (push sinyal)

`.github/workflows/telegram-signal.yml` mengirim tiap kartu baru di `signals/cards/*.json` (plus PNG dengan nama sama) ke Telegram begitu di-push ke `main`. Caption: arah, area entry, TP + pips, SL + pips, lot, trigger. Kirim manual: Actions > "Kirim sinyal ke Telegram" > Run workflow.

Setup sekali:
1. Chat @BotFather di Telegram, `/newbot`, simpan token.
2. Kirim pesan apa saja ke bot (atau tambahkan bot ke grup/channel sebagai admin), lalu buka `https://api.telegram.org/bot<TOKEN>/getUpdates` dan ambil `chat.id`.
3. Repo Settings > Secrets and variables > Actions: tambah `TELEGRAM_BOT_TOKEN` dan `TELEGRAM_CHAT_ID` (beberapa chat dipisah koma).

JSON dan PNG harus masuk di commit yang sama. Cek lokal tanpa kirim: `python3 tools/telegram_send.py signals/cards/<file>.json --dry-run`.
