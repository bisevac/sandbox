# Dünya Okyanusları

Döndürülebilir bir dünya küresi. Bir okyanusun üzerine gelince adı ve künyesi yazar,
o okyanusta yaşayan canlılar kürede işaretlenir ve sağ panelde listelenir.

## Çalıştırma

`index.html`'e çift tıkla. Build adımı, sunucu, npm, API anahtarı yok.

## Neler var

- **Beş okyanus** — Pasifik, Atlas, Hint, Güney, Arktik. Alan, en derin nokta,
  ortalama derinlik ve kısa tanıtım metni.
- **40 tür** — her biri emoji, Türkçe ad, latince ad, boy, yaşadığı derinlik ve
  küre üzerinde konumuyla.
- **Kıyı çizgisi** — Natural Earth 110m kara verisinden üretilmiş, harici harita
  servisine bağımlılık yok.

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `index.html` | Uygulamanın tamamı: okyanus + tür verisi, küre çizimi, panel |
| `ocean-map-data.js` | **Üretilmiş dosya.** Kıyı çizgisi halkaları. Elle düzenlemeyin. |
| `data/land-110m.json` | Kaynak TopoJSON (Natural Earth 110m kara) |
| `tools/build_ocean_data.py` | `data/land-110m.json` → `ocean-map-data.js` dönüştürücüsü |

Kıyı çizgisini yeniden üretmek için — **proje kökünden** çalıştırın, script yolları
çalışma dizinine göre çözer:

```bash
python3 tools/build_ocean_data.py
```

## Not

Bu proje eskiden `mrt-bis/okyanuslar.html` idi; kendi klasörüne ayrıldığında
`index.html` olarak yeniden adlandırıldı ki yayınlandığında kök adreste açılsın.
