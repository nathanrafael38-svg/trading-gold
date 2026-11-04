---
name: trading-gold
description: Rencana scalping XAUUSD per sesi (multi-timeframe M1-H4: konteks H4, bias H1, zona M15, trigger M5, entry M1) dengan lot sizing akun Exness cent. Pakai untuk /trading-gold atau saat diminta sinyal scalping gold.
---

# /trading-gold (mode scalping)

Ini SCALPING, bukan swing. Simbol utama XAUUSD; pair lain hanya kalau setupnya lebih baik (Langkah 6). Timeframe: H4 konteks, H1 bias, M15 zona, M5 trigger, M1 eksekusi. Zona harus dekat harga: maksimal $15 (150 pips) dari harga saat analisa. Zona yang lebih jauh dari itu bukan scalping: jangan dimasukkan ke sinyal.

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
# pair lain: "EURUSD=X", "GBPUSD=X", "JPY=X" (USDJPY), "GBPJPY=X", "SI%3DF" (silver)
```
   GC=F adalah futures: geser semua level dengan selisih ke harga spot terbaru dari sumber spot (basis beberapa dolar, penting karena SL cuma $5).
2. Kalau diblok: WebFetch halaman analis yang bisa dibuka (FXEmpire gold forecast, RoboForex daily gold forecast, Mitrade gold). Cari URL hari ini lewat WebSearch "XAUUSD intraday levels today <tanggal>". Ambil harga terakhir, pivot harian (P, R1, S1), high/low kemarin, support/resistance intraday.
3. Kalau sesi punya akses ke PC Nathan (computer use, read-only) dan Edge menampilkan TradingView XAUUSD, ambil screenshot H4, H1, M15, M5, M1. Jangan klik apa pun di MT5.

## Langkah 2: Filter fundamental (bukan penentu arah)
- Kalender: WebFetch `https://nfs.faireconomy.media/ff_calendar_thisweek.json`. Daftar event USD High/Medium di jendela sesi, dalam WIB (UTC+7). Tandai jam blackout (±15 menit).
- Nada pasar hari ini: satu kalimat (Fed hawkish/dovish, yield, DXY intraday, risk-off). Dipakai sebagai poin skor, bukan alasan utama entry.

## Faktor teknikal wajib (urutan prioritas dari Nathan)
1. **Trend**: alasan utama. Tidak ada entry melawan trend H1, dan tidak melawan trend H4.
2. **Supply & Demand**: zona tempat harga sudah berbalik arah beberapa kali (minimal 2 pembalikan terkonfirmasi), bukan zona sekali sentuh.
3. **Liquidity sweep**: area tempat stop menumpuk (equal high/low, high/low Asia, PDH/PDL, swing high/low jelas). Entry terbaik setelah area ini disapu lalu harga kembali.
4. **Chart pattern**: pakai kalau memang terbentuk (double top/bottom, head & shoulders, flag, triangle, wedge, channel). Jangan dipaksa.

## Langkah 3: Trend (gerbang utama)
- H4: arah trend besar dari struktur (HH+HL = naik, LH+LL = turun) dan posisi terhadap MA20 D1. Catat swing high/low H4 terakhir.
- H1: EMA50 dan EMA200 plus struktur dan BOS terakhir. Harga di atas keduanya + HH/HL = trend naik; di bawah keduanya + LH/LL = trend turun; di antara atau struktur campur = sideways.
- Aturan: sinyal hanya searah trend H1 dan tidak melawan H4. Kalau H1 sideways, hanya entry di ujung range dengan skor maksimal 3. Kalau H1 dan H4 berlawanan, tulis "trend konflik" dan maksimal skor 3.
- ATR(14) M5 dan M15. Kalau ATR M5 > $5, SL $5 masuk noise: tulis peringatan dan kurangi skor 1.

## Langkah 4: Zona Supply & Demand terkonfirmasi (M15, dicek di H1)
- Cari level harga tempat harga sudah berbalik minimal 2 kali (sentuh lalu gerak berlawanan >= 1,5 x ATR M15). Hitung jumlah pembalikannya dan tulis tanggal/jamnya di output.
- Demand = area pembalikan naik; supply = area pembalikan turun. Bekas support yang jebol jadi supply (flip), dan sebaliknya; flip yang sudah dites ulang dan bertahan dihitung sebagai konfirmasi.
- Zona harus searah trend (demand saat trend naik, supply saat trend turun), maksimal $15 dari harga, lebar <= $3 (kalau lebih lebar, ambil sisi proksimal).
- Peringatan: zona yang sudah dites 4 kali atau lebih makin lemah (order sudah terserap). Tulis catatan dan kurangi skor 1.

## Langkah 5: Liquidity sweep, chart pattern, dan trigger (M5/M1, dieksekusi Nathan)
- Petakan area likuiditas di dekat zona: equal high/low, high/low Asia, PDH/PDL, swing high/low M15, angka bulat.
- Trigger utama: harga menyapu area likuiditas di atas supply / di bawah demand, lalu candle M5 close kembali ke dalam zona. Alternatif: CHoCH M5 searah trend di zona.
- M1 untuk presisi: setelah trigger M5, entry di retest CHoCH M1. SL tetap $5 dan harus di luar wick sweep; kalau tidak muat, skip.
- Chart pattern (kalau ada): tulis nama pattern, timeframe, neckline/batas, dan target measured move. Pattern breakout + retest boleh jadi trigger kalau searah trend.
- Setup lanjutan: level kunci jebol dengan close M5 searah trend, lalu entry di retest.

## Langkah 6: Indeks dan pair lain
- DXY: arah intraday (M15/H1) dan level terdekat. Untuk XAUUSD dan pair XXXUSD, DXY naik = tekanan sell, DXY turun = dukungan buy. Korelasi ke gold bisa patah (Okt 2026); kalau patah, tulis.
- JPYX (dibaca sebagai indeks yen / JXY): arah yen untuk pair JPY. Kalau data JXY tidak ada, pakai kebalikan USDJPY sebagai proxy dan tulis itu.
- Scan singkat EURUSD, GBPUSD, USDJPY, GBPJPY, XAGUSD dengan faktor yang sama (trend, zona terkonfirmasi, sweep). Masukkan maksimal 1 pair tambahan ke sinyal, hanya kalau skornya >= 4 dan lebih baik dari XAUUSD. Sebutkan nama pair lain yang dilewati dan alasan singkatnya.
- Lot pair FX (akun cent, pip = 0,0001; JPY pip = 0,01): 1.00 lot ≈ 10 USC per pip untuk XXXUSD; pair JPY ≈ 1000/USDJPY USC per pip. Lot = 24 USC / (50 pip x nilai pip per lot). EURUSD/GBPUSD: 0.04. GBPJPY/USDJPY di ~155: 0.07. Verifikasi nilai pip di MT5.

## Langkah 7: Skor
Gerbang: trend searah (Langkah 3) dan zona terkonfirmasi >= 2 pembalikan (Langkah 4). Kalau salah satu gagal: NO TRADE untuk zona itu.
Lalu skor 0–5, satu poin masing-masing:
1. Trend H1 dan H4 searah (bukan sekadar tidak berlawanan).
2. Zona punya >= 2 pembalikan terkonfirmasi dan dites < 4 kali.
3. Ada liquidity sweep yang jelas di zona (atau area likuiditas tepat di balik zona, siap disapu).
4. Konfirmasi tambahan: chart pattern searah, ATAU indeks (DXY/JXY) searah.
5. Tidak ada event USD High di jendela sesi selain blackout yang bisa dihindari; nada fundamental tidak berlawanan; spread normal.

Skor >= 4: rencana aktif. Skor 3: aktif, lot setengah. Skor <= 2: NO TRADE.

## Langkah 8: Output (format sinyal + gambar)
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
Trend: H4 <..>, H1 <..> | DXY <..> | JXY <..> (kalau pair JPY)
1) <PAIR> SELL area X-X (entry ~X) | TP1 X (+50 pips) TP2 X (+100 pips) | SL X (-50 pips) | lot 0.04 | skor N/5
   Zona: N pembalikan (<jam/tanggal>) | Likuiditas: <area sweep> | Pattern: <nama/tidak ada>
   Trigger: <...>
2) BUY ...
Berita: <jam WIB>. Mode B: lot X.XX, rugi di SL XXXX USC.
```
Juga tulis teks yang sama ke `signals/YYYY-MM-DD.md` (London) atau `signals/YYYY-MM-DD-ny.md` (New York).

Baris push satu kalimat, <= 200 karakter, tanpa markdown, contoh:
`XAU London: SELL 3939-3942 SL 3944 (-50p) TP 3934/3929 (+50/+100p) 0.04 lot skor 4/5 s/d 17:00 WIB`
Kalau sesi ini berjalan dari jadwal otomatis, jadikan baris push itu kalimat pertama ringkasan akhir (itu yang muncul di notifikasi HP).

## Langkah 9: Jurnal
Tambahkan satu baris per zona ke `signals/journal.csv`: `tanggal,sesi,arah,entry,sl,tp1,skor,status` (status awal `open`). Di run berikutnya, cek rencana sebelumnya dari data harga: tidak tersentuh / kena SL / TP1 / TP2 / kedaluwarsa, lalu update status. Hitung win rate dan R rata-rata kumulatif dan tampilkan di output. Tanpa jurnal, aturan ini tidak bisa dibuktikan punya edge.
