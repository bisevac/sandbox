# Türkiye Hava Durumu Haritası

81 ilin güncel hava durumunu Türkiye haritası üzerinde gösteren tek sayfalık uygulama.
İl üzerine gelince özet, tıklayınca 7 günlük tahmin.

## Çalıştırma

`index.html`'e çift tıkla. Build adımı, sunucu, npm, API anahtarı yok.

## Neler var

- **81 il** kendi çizdiğimiz SVG harita üzerinde (harici harita servisine bağımlılık yok)
- **Hover** → sıcaklık, nem, yağış, rüzgar
- **Tıklama** → 7 günlük tahmin (max/min, yağış olasılığı, rüzgar, hava ikonu)
- **Üç mod** → Sıcaklık / Yağış / Rüzgar; harita renklendirmesi ve lejant değişir
- **İl arama** → Türkçe karakterden bağımsız (`istanbul` → İstanbul, `sanli` → Şanlıurfa)
- **Sıralama** → aktif moda göre ilk 5 / son 5 il, tıklanabilir
- **Çevrimdışı davranışı** → harita gri çizilir, hata şeridi + "Tekrar dene" çıkar

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `index.html` | Hava durumu uygulamasının tamamı: stil, state, veri katmanı, render |
| `map-data.js` | **Üretilmiş dosya.** 81 ilin SVG path'i + merkez koordinatı. Elle düzenlemeyin. |
| `data/tr-cities.json` | Kaynak GeoJSON (il sınırları) |
| `tools/build_map_data.py` | `data/tr-cities.json` → `map-data.js` dönüştürücüsü |
| `docs/superpowers/specs/` | Tasarım dokümanı |
| `docs/superpowers/plans/` | Implementasyon planı |

Haritayı yeniden üretmek için:

```bash
python3 tools/build_map_data.py
```

## Veri kaynağı

[Open-Meteo](https://open-meteo.com/) Forecast API — ücretsiz, API anahtarı gerektirmez.
Açılışta 81 ilin verisi **tek istekte** alınır; mod değiştirmek yeni istek atmaz.

Eşleme il adı metniyle değil, isteğe gönderilen koordinat **sırasıyla** yapılır. Dönen
dizinin uzunluğu gönderilen il sayısıyla uyuşmazsa hiç veri gösterilmez — kaydırılmış
(yanlış ile ait) değer ekrana basılmasın diye.

## Renk seçimi

- **Sıcaklık** — diverging: 0 °C'de nötr gri (donma noktası), soğukta mavi, sıcakta
  kırmızı. Koyu zeminde parlaklık sabit tutulur; sinyali hue ve doygunluk taşır
  (doygunluk 0 °C'de en düşük, iki yana artar).
- **Yağış / rüzgar** — sequential, tek hue (mavi / mor), sönük → parlak.
- Eşikler **sabit**. Veriye göre yeniden ölçeklenmez, böylece aynı renk gün içinde
  aynı anlamı korur.
- Rampalar göz kararıyla değil OKLab'de ölçülerek seçildi: parlaklık adımları tek
  yönlü ve en düşük durak zeminden ayrılabilecek kadar uzak (yağış 0 mm olduğunda
  iller kaybolmasın diye).

## Bilinen sınırlar

- Otomatik test yok — kısa süreli bir çalışma olduğu için kapsam dışı bırakıldı.
  `tools/build_map_data.py` çıktısı makine tarafından doğrulanıyor; arayüz elle
  kontrol edildi.
- Klavye ile haritada gezinme yok; her ile klavyeyle erişim arama kutusu üzerinden.
- Masaüstü öncelikli. 900px altında detay paneli haritanın altına iner.
