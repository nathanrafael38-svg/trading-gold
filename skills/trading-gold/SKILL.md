---
name: trading-gold
description: Analisa harian XAUUSD (fundamental, teknikal H4/H1, zona supply/demand) lalu keluarkan satu sinyal terbaik dengan lot sizing akun Exness cent. Pakai untuk /trading-gold atau saat diminta sinyal gold.
---

# /trading-gold

Tujuan: satu sinyal XAUUSD terbaik hari ini (atau "NO TRADE"), dengan lot untuk akun Exness Standard Cent (XAUUSDc). Bahasa output: Indonesia, tegas, tanpa basa-basi.

## Aturan keras
- JANGAN PERNAH membuka, mengubah, atau menutup order di MT5 / akun mana pun. Akun Nathan REAL. Output hanya sinyal.
- Jangan mengarang harga atau level. Setiap angka harus punya sumber + jam. Kalau data candle tidak tersedia, tulis jelas "zona dari analis, bukan dari candle".
- "NO TRADE" adalah output yang sah. Lebih baik skip daripada memaksa sinyal.

## Parameter akun (default, bisa ditimpa argumen)
- Equity: 800 USC (Exness cent, simbol `XAUUSDc`).
- SL: 50 pips = $5 pergerakan harga gold (= 500 point di harga 2 desimal / 5000 point di 3 desimal).
- Nilai kontrak: 1.00 lot XAUUSDc, gerak $1 = 100 USC. Jadi 0.01 lot = 1 USC per $1. (Verifikasi sekali di MT5: Symbol > Specification. Kalau beda, ganti konstanta ini.)
- Mode A (default) risk 3%: lot = (equity x 0.03) / (SL$ x 100). Untuk 800 USC dan SL $5: 24 / 500 = 0.048, jadi pakai **0.04 lot (risk 20 USC, 2,5%)** atau 0.05 (25 USC, 3,1%). Bulatkan ke bawah.
- Mode B (fallback) target 2000 USC/hari: lot = 2000 / (TP$ x 100). TP $10 berarti 2.00 lot, dan kerugian kalau kena SL $5 = 1000 USC, lebih besar dari equity 800. Tampilkan angka ini apa adanya setiap kali Mode B dipakai. Nathan sudah memilih mengabaikan risiko MC; jangan ceramah, cukup tampilkan angka kerugian di SL.

## Langkah 1: Data harga
Coba urutan ini, berhenti di yang pertama berhasil:

1. Yahoo Finance via Python (butuh host `query1.finance.yahoo.com` di-allow di network policy environment):
```python
import json, urllib.request, statistics as st
def get(sym, iv, rng):
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval={iv}&range={rng}"
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=15))["chart"]["result"][0]
    q=r["indicators"]["quote"][0]
    return [(t,o,h,l,c) for t,o,h,l,c in zip(r["timestamp"],q["open"],q["high"],q["low"],q["close"]) if c]
h1=get("GC%3DF","60m","60d")   # gold futures, dekat spot (selisih basis beberapa dolar)
dxy=get("DX-Y.NYB","1d","6mo")
```
   H4 = resample H1 per 4 candle (pakai jam UTC 0,4,8,...). Catat bahwa GC=F adalah futures: geser level dengan selisih ke harga spot terbaru dari sumber spot.
2. Kalau diblok: WebFetch halaman analis yang terbukti bisa dibuka: FXEmpire gold forecast, RoboForex daily gold forecast, Mitrade gold. Ambil harga terakhir, MA, support/resistance, pivot. Cari URL hari ini lewat WebSearch "XAUUSD forecast today <tanggal>".
3. Kalau sesi punya akses ke PC Nathan (computer use, read-only) dan Edge menampilkan TradingView XAUUSD, ambil screenshot H4 dan H1 untuk konfirmasi visual. Jangan klik apa pun di MT5.

## Langkah 2: Fundamental
- Kalender: WebFetch `https://nfs.faireconomy.media/ff_calendar_thisweek.json`. Ambil event USD impact High dan Medium untuk 24 jam ke depan. Konversi ke WIB (UTC+7).
- Fed: WebSearch "CME FedWatch probability" untuk peluang cut/hike rapat berikutnya, dan pernyataan pejabat Fed 48 jam terakhir.
- DXY dan US10Y real yield: arah 5 hari terakhir.
- Catatan: korelasi negatif gold vs DXY sering patah (Okt 2026 gold turun walau DXY turun karena ekspektasi hike Fed). Jangan jadikan DXY satu-satunya filter. Tulis driver dominan hari ini (Fed / yield / DXY / risk-off / geopolitik).
- Bias fundamental: Bullish / Bearish / Netral, satu kalimat alasan.

## Langkah 3: Teknikal
- Trend H4 dan H1: EMA20, EMA50, EMA200 (posisi harga dan urutan EMA).
- Struktur: swing high/low terakhir (fractal 2 kiri 2 kanan). HH+HL = bullish, LH+LL = bearish. Catat BOS / CHoCH terakhir.
- ATR(14) H1 dan D1. Kalau SL $5 < 0,5 x ATR H1, tulis peringatan: SL berada di dalam noise.
- Bias teknikal: Bullish / Bearish / Range.

## Langkah 4: Zona entry supply/demand
- Demand: candle base (1–3 candle body kecil) sebelum impuls naik yang memecah swing high, impuls >= 1,5 x ATR. Supply: kebalikannya.
- Zona = high–low base. Prioritaskan zona fresh (belum disentuh ulang), searah trend H4, dan dekat confluence (EMA50 H4, pivot harian, angka bulat).
- Pilih maksimal 2 zona: satu searah trend (prioritas), satu counter-trend (opsional, ukuran setengah).

## Langkah 5: Skor dan pilih sinyal
Skor 0–5, satu poin masing-masing:
1. Bias fundamental searah sinyal.
2. Trend H4 searah.
3. Struktur H1 searah (atau CHoCH di zona).
4. Zona fresh dengan confluence.
5. Tidak ada event High USD dalam 2 jam dari waktu entry yang mungkin.

Skor >= 4: sinyal. Skor 3: sinyal "waspada", lot setengah. Skor <= 2: NO TRADE.
Kalau harga sekarang di tengah range (jauh dari zona), sinyal = pending limit di zona, bukan market order.

## Langkah 6: Output
Tulis ke `/mnt/project-files/analysis/signals/YYYY-MM-DD.md` (buat folder kalau belum ada):

```
# XAUUSD sinyal YYYY-MM-DD HH:MM WIB
Harga: X (sumber, jam)
Fundamental: <bias> karena <driver>. Event: <daftar WIB>
Teknikal: H4 <bias>, H1 <bias>, ATR H1 $X
Sinyal: BUY LIMIT / SELL LIMIT / NO TRADE
Entry: X  SL: X ($5)  TP1: X (1:2)  TP2: X
Lot Mode A: 0.0X (risk XX USC)
Lot Mode B: X.XX (target 2000 USC, rugi di SL XXXX USC)
Skor: N/5  Batal jika: <kondisi>
Sumber: <link>
```
Lalu baris push satu kalimat, <= 200 karakter, tanpa markdown, contoh:
`XAU SELL LIMIT 4065 SL 4070 TP 4055/4045 lot 0.04 skor 4/5 batal H4 close>4075`

Kalau sesi ini berjalan dari jadwal otomatis, jadikan baris push itu kalimat pertama ringkasan akhir sesi (itu yang muncul di notifikasi HP).

## Langkah 7: Jurnal
Tambahkan satu baris ke `/mnt/project-files/analysis/signals/journal.csv`: `tanggal,arah,entry,sl,tp1,skor,status` (status awal `open`). Di run berikutnya, cek sinyal kemarin: apakah entry tersentuh, kena TP atau SL (dari data harga), lalu update status. Hitung win rate kumulatif dan tampilkan di output. Tanpa jurnal, skill ini tidak bisa dibuktikan punya edge.
