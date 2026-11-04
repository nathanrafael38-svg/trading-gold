---
name: trading-gold
description: Rencana scalping XAUUSD per sesi (multi-timeframe M1-H4: konteks H4, bias H1, zona M15, trigger M5, entry M1) dengan lot sizing akun Exness cent. Pakai untuk /trading-gold atau saat diminta sinyal scalping gold.
---

# /trading-gold (mode scalping)

Ini SCALPING, bukan swing. Timeframe: H4 konteks, H1 bias, M15 zona, M5 trigger, M1 eksekusi. Zona harus dekat harga: maksimal $15 (150 pips) dari harga saat analisa. Zona yang lebih jauh dari itu bukan scalping: jangan dimasukkan ke sinyal.

Tujuan: rencana scalping XAUUSD untuk sesi berikutnya (London 14:00–17:00 WIB atau New York 19:30–23:00 WIB). Isinya 1–2 zona dan trigger M5 yang dieksekusi Nathan sendiri, atau "NO TRADE". Bahasa output: Indonesia, tegas, tanpa basa-basi.

## Aturan keras
- JANGAN PERNAH membuka, mengubah, atau menutup order di MT5 / akun mana pun. Akun Nathan REAL. Output hanya rencana.
- Jangan mengarang harga atau level. Setiap angka harus punya sumber + jam. Kalau data candle M15/M5 tidak tersedia, tulis jelas "zona dari level analis, bukan candle; trigger M5 wajib dicek manual".
- Sinyal scalping basi cepat. Setiap rencana wajib punya jam kedaluwarsa (maks 3 jam setelah dibuat, atau akhir sesi).
- "NO TRADE" adalah output yang sah.

## Parameter akun (default, bisa ditimpa argumen)
- Equity: 800 USC (Exness cent, simbol `XAUUSDc`).
- SL: 50 pips = $5 pergerakan harga gold (= 500 point di harga 2 desimal / 5000 point di 3 desimal).
- Nilai kontrak: 1.00 lot XAUUSDc, gerak $1 = 100 USC. Jadi 0.01 lot = 1 USC per $1. (Verifikasi sekali di MT5: Symbol > Specification. Kalau beda, ganti konstanta ini.)
- Mode A (default) risk 3%: lot = (equity x 0.03) / (SL$ x 100). Untuk 800 USC dan SL $5: 24 / 500 = 0.048, jadi **0.04 lot (risk 20 USC, 2,5%)**. Bulatkan ke bawah.
- Mode B (fallback) target 2000 USC/hari: lot = 2000 / (TP$ x 100). TP $10 berarti 2.00 lot, rugi di SL $5 = 1000 USC, lebih besar dari equity 800. Tampilkan angka ini apa adanya. Nathan sudah memilih mengabaikan risiko MC; jangan ceramah.
- Spread: SL $5 ikut termakan spread. Kalau spread XAUUSDc > $0,40 saat entry, skip.

## Manajemen scalping
- TP1 = +$5 (1:1), tutup 50% dan geser SL ke BE. TP2 = +$10 (1:2) atau level likuiditas berikutnya, mana yang lebih dekat.
- Maksimal 2 entry per sesi. Berhenti di sesi itu setelah 2 loss, atau setelah TP2 tercapai sekali.
- Tidak entry 15 menit sebelum sampai 15 menit sesudah rilis USD High impact. Tidak entry di 30 menit pertama setelah NFP/CPI/FOMC.
- Kalau trigger tidak muncul sebelum jam kedaluwarsa, rencana batal. Jangan dikejar.

## Langkah 1: Data harga
Coba urutan ini, berhenti di yang pertama berhasil:

1. Yahoo Finance via Python (butuh host `query1.finance.yahoo.com` di-allow di network policy environment):
```python
import json, urllib.request
def get(sym, iv, rng):
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval={iv}&range={rng}"
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=15))["chart"]["result"][0]
    q=r["indicators"]["quote"][0]
    return [(t,o,h,l,c) for t,o,h,l,c in zip(r["timestamp"],q["open"],q["high"],q["low"],q["close"]) if c]
h4src=get("GC%3DF","60m","60d")  # resample per 4 jam untuk H4
h1=get("GC%3DF","60m","30d")
m15=get("GC%3DF","15m","10d")
m5=get("GC%3DF","5m","5d")
m1=get("GC%3DF","1m","1d")
dxy=get("DX-Y.NYB","15m","5d")
```
   GC=F adalah futures: geser semua level dengan selisih ke harga spot terbaru dari sumber spot (basis beberapa dolar, penting karena SL cuma $5).
2. Kalau diblok: WebFetch halaman analis yang bisa dibuka (FXEmpire gold forecast, RoboForex daily gold forecast, Mitrade gold). Cari URL hari ini lewat WebSearch "XAUUSD intraday levels today <tanggal>". Ambil harga terakhir, pivot harian (P, R1, S1), high/low kemarin, support/resistance intraday.
3. Kalau sesi punya akses ke PC Nathan (computer use, read-only) dan Edge menampilkan TradingView XAUUSD, ambil screenshot H4, H1, M15, M5, M1. Jangan klik apa pun di MT5.

## Langkah 2: Filter fundamental (bukan penentu arah)
- Kalender: WebFetch `https://nfs.faireconomy.media/ff_calendar_thisweek.json`. Daftar event USD High/Medium di jendela sesi, dalam WIB (UTC+7). Tandai jam blackout (±15 menit).
- Nada pasar hari ini: satu kalimat (Fed hawkish/dovish, yield, DXY intraday, risk-off). Dipakai sebagai poin skor, bukan alasan utama entry.

## Langkah 3: Konteks H4 dan bias H1
- H4: arah trend besar dan level kunci (swing high/low H4, MA20 D1). Sinyal melawan H4 maksimal skor 3.
- EMA50 dan EMA200 H1: harga di atas keduanya = bias buy, di bawah keduanya = bias sell, di antara = netral (hanya entry di ujung range).
- Struktur H1: HH+HL / LH+LL, BOS terakhir.
- ATR(14) M5 dan M15. Kalau ATR M5 > $5, SL $5 masuk noise: tulis peringatan dan kurangi skor 1.

## Langkah 4: Zona M15
- Level likuiditas: high/low sesi Asia, high/low kemarin (PDH/PDL), pivot harian, angka bulat kelipatan $10.
- Demand M15: base 1–3 candle sebelum impuls naik >= 2 x ATR M15 yang memecah swing high. Supply: kebalikannya.
- Prioritas: zona fresh, searah bias H1, berimpit dengan level likuiditas. Pilih maksimal 2 zona (satu buy, satu sell, atau dua searah bias).
- Lebar zona harus <= $3. Zona lebih lebar dari itu tidak cocok untuk SL $5: ambil sisi proksimal saja.

## Langkah 5: Trigger M5 (dieksekusi Nathan)
Salah satu, setelah harga masuk zona:
- BUY: sweep low zona atau low Asia, lalu candle M5 close kembali di atas level itu, ATAU CHoCH bullish M5 (break lower high terakhir).
- SELL: sweep high zona atau high Asia, lalu candle M5 close kembali di bawah level itu, ATAU CHoCH bearish M5 (break higher low terakhir).
- Entry di close candle trigger atau limit di retest 50% candle trigger. SL $5 dari entry, harus di luar wick sweep; kalau tidak muat, skip.
- M1 (opsional, untuk entry lebih presisi): setelah trigger M5, tunggu CHoCH M1 searah lalu entry di retest-nya. SL tetap $5.
- Setup lanjutan (continuation): kalau level kunci terdekat (pivot, high/low Asia) jebol dengan M5 close, entry di retest level itu searah breakout.

## Langkah 6: Skor
Skor 0–5 per zona, satu poin masing-masing:
1. Searah bias H1 dan tidak melawan trend H4.
2. Zona fresh M15 dan berimpit level likuiditas (Asia high/low, PDH/PDL, pivot, angka bulat).
3. Ada sweep likuiditas yang jelas di zona (stop hunt), bukan cuma sentuhan.
4. Nada fundamental searah, atau netral tanpa berita besar.
5. Tidak ada event USD High di jendela sesi selain jam blackout yang bisa dihindari; spread normal.

Skor >= 4: rencana aktif. Skor 3: aktif, lot setengah (0.02). Skor <= 2: NO TRADE.

## Langkah 7: Output (format sinyal + gambar)
Format wajib, untuk setiap zona:
1. Gambar (kartu sinyal PNG)
2. Area entry + jenis entry (BUY/SELL, setelah konfirmasi M5)
3. Area TP + pips (TP1 +50 pips, TP2 +100 pips; 1 pip = $0,10)
4. SL + pips (-50 pips)

Cara membuat gambar:
- `pip install -q matplotlib` kalau belum ada.
- Tulis spec JSON ke `signals/cards/YYYY-MM-DD-<sesi>.json` (lihat docstring `tools/signal_card.py` dan contoh `signals/cards/2026-11-04-london.json`): title, time, price, source, valid_until, bias, note, levels (pivot, S1/R1, high/low Asia, PDH/PDL), signals (side, zone, entry, sl, tp[2], trigger, lot, score, type).
- `python3 tools/signal_card.py <spec.json> signals/cards/YYYY-MM-DD-<sesi>.png`, lalu buka PNG-nya dan cek tidak ada teks terpotong.
- Gambar ini skema level, bukan chart candle. Tulis itu di field note kalau zona berasal dari level analis.
- Salin PNG ke `/mnt/project-files/analysis/signals/` dan lampirkan ke balasan (attached_outputs) supaya muncul di thread.

Teks balasan (selain gambar), singkat:
```
XAUUSD <sesi> | harga X (sumber, jam) | s/d HH:MM WIB
1) SELL area X-X (entry ~X) | TP1 X (+50 pips) TP2 X (+100 pips) | SL X (-50 pips) | lot 0.04 | skor N/5
   Trigger: <...>
2) BUY ...
Berita: <jam WIB>. Mode B: lot X.XX, rugi di SL XXXX USC.
```
Juga tulis teks yang sama ke `signals/YYYY-MM-DD.md` (London) atau `signals/YYYY-MM-DD-ny.md` (New York).

Baris push satu kalimat, <= 200 karakter, tanpa markdown, contoh:
`XAU London: SELL 3939-3942 SL 3944 (-50p) TP 3934/3929 (+50/+100p) 0.04 lot skor 4/5 s/d 17:00 WIB`
Kalau sesi ini berjalan dari jadwal otomatis, jadikan baris push itu kalimat pertama ringkasan akhir (itu yang muncul di notifikasi HP).

## Langkah 8: Jurnal
Tambahkan satu baris per zona ke `signals/journal.csv`: `tanggal,sesi,arah,entry,sl,tp1,skor,status` (status awal `open`). Di run berikutnya, cek rencana sebelumnya dari data harga: tidak tersentuh / kena SL / TP1 / TP2 / kedaluwarsa, lalu update status. Hitung win rate dan R rata-rata kumulatif dan tampilkan di output. Tanpa jurnal, aturan ini tidak bisa dibuktikan punya edge.
