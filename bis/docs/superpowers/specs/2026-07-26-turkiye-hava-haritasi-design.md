# Türkiye Hava Durumu Haritası — Tasarım

**Tarih:** 2026-07-26
**Durum:** Onaylandı, implementasyona hazır

## Amaç

Türkiye haritası üzerinde 81 ilin güncel hava durumunu tek bakışta gösteren, il üzerine gelince özet, il'e tıklayınca 7 günlük tahmin veren tek sayfalık web uygulaması.

Bağlam: kısa süreli bir yarışma çalışması. Öncelik hızlı ve gösterişli bir çalışan ürün; ücretsiz ve anahtar gerektirmeyen veri kaynakları kullanılacak.

## Kapsam

**Dahil:**
- 81 ilin SVG haritası (kendi çizimimiz, harici harita servisi yok)
- Hover'da özet: sıcaklık, nem, yağış, rüzgar
- Tıklamada 7 günlük tahmin paneli
- Sıcaklık / Yağış / Rüzgar renklendirme modları
- İl arama kutusu
- En sıcak 5 / en soğuk 5 il paneli

**Dahil değil (YAGNI):**
- İlçe bazlı veri
- Geçmiş hava verisi, grafik/trend
- Kullanıcı hesabı, favori il kaydetme
- Mobil için ayrı tasarım (responsive olacak ama masaüstü öncelikli)
- Otomatik test altyapısı (aşağıdaki "Doğrulama" bölümüne bakın)

## Teknik Kararlar

| Karar | Seçim | Neden |
|---|---|---|
| Kurulum | Tek dosya `index.html`, inline CSS + JS | Build/npm yok, çift tıkla açılır. Bu boyutta framework kazancı yok. |
| Veri kaynağı | Open-Meteo Forecast API | Ücretsiz, API key gerektirmez, çoklu koordinat destekler, nem/yağış/rüzgar + 7 gün verir. |
| Harita | GeoJSON'dan üretilmiş gömülü SVG path'ler | Harici servise bağımlılık yok, harita çevrimdışı da çizilir. |
| Repo | Git yok, dosya olarak kalıyor | Kullanıcı tercihi. |

## Mimari

Üç bileşen, net sınırlarla:

### 1. Harita verisi üretici (tek seferlik, `tools/build_map_data.py`)

**Ne yapar:** `tr-cities-utf8.json` (81 illik GeoJSON, MultiPolygon) girdisini alır, `map-data.js` üretir.

**Çıktı:** Her il için tek bir nesne —
```js
{ name: "Adana", path: "M120.4 380.1L...", lat: 37.29, lon: 35.42 }
```

**Sorumlulukları:**
- Coğrafi koordinatları SVG viewBox'a yansıtmak (basit eşdikdörtgen projeksiyon, Türkiye ölçeğinde görsel olarak yeterli)
- Path'leri sadeleştirmek: koordinatları 1 ondalığa yuvarla, ardışık aynı noktaları at. Amaç gömülü verinin ~150 KB altında kalması.
- Her il için ağırlık merkezini (centroid) hesaplamak — hava verisi bu koordinatla çekilecek
- İl adlarını görüntüleme adına normalize etmek (`Afyon` → `Afyonkarahisar`, `Içel` → `Mersin` gibi kaynak verideki eski/kısa adlar)

**Bağımlılık:** Sadece Python standart kütüphanesi.

Bu script bir kez çalışır, çıktısı `index.html` içine gömülür. Uygulamanın çalışma zamanında bu scripte ihtiyacı yoktur.

### 2. Veri katmanı (`index.html` içinde, `weather.js` bloğu)

**Ne yapar:** 81 ilin koordinatını Open-Meteo'ya gönderir, sonucu il adıyla anahtarlanmış bir hava verisi sözlüğü olarak döndürür. Eşleme il adı metnine değil, isteğe gönderilen koordinat sırasına (index) dayanır — ad sadece sonucu anahtarlamak ve ekranda göstermek için kullanılır.

**İstek:**
```
https://api.open-meteo.com/v1/forecast
  ?latitude=<81 virgüllü>&longitude=<81 virgüllü>
  &current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code
  &daily=temperature_2m_max,temperature_2m_min,precipitation_sum,
         precipitation_probability_max,wind_speed_10m_max,weather_code
  &forecast_days=7&timezone=Europe%2FIstanbul
```

Çoklu koordinatta API bir dizi döndürür; sıra gönderilen sırayla aynıdır ve eşleme buna dayanır. İstek URL uzunluğu veya API koordinat limiti nedeniyle tek istek reddedilirse iller 30'luk gruplara bölünüp paralel istek atılır — arayüz açısından fark etmez.

**Arayüzü:** `loadWeather(provinces) -> Promise<Map<name, ProvinceWeather>>`, burada `ProvinceWeather` = `{ current: {...}, daily: [7 gün] }`.

Uygulamanın kalanı Open-Meteo'nun alan adlarını bilmez; bu katman veriyi kendi iç modelimize çevirir. Kaynak değişirse sadece burası değişir.

### 3. Arayüz katmanı (`index.html` içinde, `ui.js` bloğu)

Tek bir `state` nesnesi tutar: `{ mode, weather, selected, hovered, search, error }`. Her etkileşim state'i günceller ve etkilenen kısmı yeniden çizer.

**Bileşenler:**
- **Harita** — `<svg>` içinde il başına bir `<path>`. Dolgu rengi aktif moda ve o ilin değerine göre. Hover'da kenar vurgusu.
- **Tooltip** — imleci takip eder, hover edilen ilin adı + sıcaklık, nem, yağış, rüzgar.
- **Detay paneli** — sağda, seçili il için: o anki durum + 7 gün listesi (gün adı, max/min, yağış olasılığı, max rüzgar, hava ikonu). Seçim yoksa kısa bir "bir il seçin" mesajı.
- **Mod sekmeleri** — Sıcaklık / Yağış / Rüzgar. Sadece renklendirmeyi ve lejantı değiştirir, yeni istek atmaz (tüm veri ilk istekte gelir).
- **Arama** — yazarken il listesini filtreler; seçimde ilgili ili seçili yapar ve haritada vurgular.
- **Sıralama paneli** — aktif moda göre ilk 5 / son 5 il, satıra tıklayınca o il seçilir.

**Renklendirme:** Her mod için sabit, renk körlüğüne uygun bir rampa ve her modun altında değer aralıklarını gösteren lejant:
- Sıcaklık: mavi → kırmızı
- Yağış: açık → koyu mavi
- Rüzgar: açık → koyu mor

Skalalar sabit eşiklerle çalışır (veriye göre dinamik değil) — böylece renk aynı anlamı korur ve gün içinde kayma olmaz.

**Tema:** Koyu tema, masaüstü öncelikli. Dar ekranlarda detay paneli haritanın altına iner.

## Veri Akışı

```
Açılış
  → gömülü map-data.js ile harita hemen çizilir (gri, "yükleniyor")
  → loadWeather(81 il) tek istek
  → state.weather dolar → harita boyanır, sıralama paneli dolar
  → kullanıcı hover / tıkla / mod değiştir → sadece state güncellenir, yeni istek yok
```

Harita hava verisini beklemez: kullanıcı ilk saniyede haritayı görür, veri gelince renklenir.

## Hata Durumları

| Durum | Davranış |
|---|---|
| İnternet yok / API erişilemiyor | Harita gri kalır, üstte "Hava verisi alınamadı" şeridi + "Tekrar dene" butonu. Uygulama çalışmaya devam eder. |
| API kısmi veri döndü (bazı iller eksik) | O iller gri kalır, tooltip'te "veri yok". Diğer iller normal çalışır. |
| Tek istek reddedildi (limit/URL uzunluğu) | 30'luk gruplara bölüp tekrar dener. Hepsi başarısızsa yukarıdaki hata şeridi. |
| Dönen dizi uzunluğu gönderilen il sayısıyla uyuşmuyor | Eşleme yapılmaz, hata şeridi gösterilir. Kaydırılmış (yanlış ile ait) veri asla ekrana basılmaz. |

## Doğrulama

Bu ölçekte ve bu sürede otomatik test altyapısı kurmak bilinçli olarak kapsam dışı. Yerine iki adımlı elle doğrulama:

**1. Veri üretici çıktısı (script çalıştıktan sonra kontrol edilir):**
- Tam 81 il var
- Her ilin boş olmayan bir `path`'i var
- Tüm centroid'ler Türkiye sınırları içinde (lat 35.8–42.2, lon 25.6–45.0)
- Üretilen dosya boyutu ~150 KB altında

**2. Uygulama (tarayıcıda elle):**
- Harita 81 ille eksiksiz çiziliyor, iller üst üste binmiyor
- Hover doğru ili ve makul değerleri gösteriyor
- Tıklama 7 günlük paneli açıyor, günler bugünden başlıyor
- Üç mod arasında geçişte renkler ve lejant değişiyor
- Arama filtreliyor ve seçim haritayı vurguluyor
- İnternet kapatıldığında hata şeridi çıkıyor, sayfa boş kalmıyor

## Riskler

| Risk | Karşılık |
|---|---|
| Open-Meteo 81 koordinatı tek istekte kabul etmez | Gruplara bölme mantığı zaten tasarımda var. |
| Sadeleştirme sonrası harita çirkin/bozuk görünür | Yuvarlama hassasiyeti ayarlanabilir bir parametre; gerekirse 2 ondalığa çıkılır (dosya büyür, görünüm düzelir). |
| GeoJSON'daki il adları Open-Meteo'ya değil bize ait — eşleme kendi içimizde | Eşleme il adı üzerinden değil, gönderim sırası (index) üzerinden yapılır; ad sadece görüntüleme için. |
