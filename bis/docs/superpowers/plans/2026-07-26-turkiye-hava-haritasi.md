# Türkiye Hava Durumu Haritası — Implementasyon Planı

> **For agentic workers:** Bu plan görev görev uygulanır. Adımlar `- [ ]` kutularıyla takip edilir.

**Goal:** 81 ilin güncel hava durumunu Türkiye haritası üzerinde gösteren, hover'da özet ve tıklamada 7 günlük tahmin veren tek sayfalık uygulama.

**Architecture:** Tek seferlik bir Python scripti GeoJSON'u SVG path'lerine + il merkez koordinatlarına çevirip `map-data.js` üretir. `index.html` bu veriyi okuyup haritayı çizer, Open-Meteo'dan tek istekle 81 ilin verisini alır, tek bir `state` nesnesi üzerinden render eder.

**Tech Stack:** Vanilla HTML/CSS/JS (build yok, npm yok), Python 3 stdlib (sadece veri üretimi için), Open-Meteo Forecast API (anahtar gerektirmez).

**Doğrulanmış varsayımlar (ölçüldü, tahmin değil):**
- Open-Meteo 81 koordinatı tek istekte kabul ediyor (`http 200`, URL 1924 karakter, dönen dizi 81 elemanlı, 7 gün eksiksiz)
- Kaynak GeoJSON: 81 feature, 64 `Polygon` + 17 `MultiPolygon`, `properties.name` mevcut
- Centroid'ler Türkiye sınırları içinde: lat 36.38–41.77, lon 26.52–44.28

---

## Dosya Yapısı

| Dosya | Sorumluluk |
|---|---|
| `data/tr-cities.json` | Kaynak GeoJSON (81 il sınırı). Hazır, değişmeyecek. |
| `tools/build_map_data.py` | Tek seferlik dönüştürücü: GeoJSON → SVG path + centroid. Uygulama çalışma zamanında buna ihtiyaç duymaz. |
| `map-data.js` | Üretilen veri: `window.TR_PROVINCES = [{name, path, lat, lon}, ...]`. Elle düzenlenmez. |
| `index.html` | Uygulamanın tamamı: stil, state, veri katmanı, render. |

**Not (spec'ten sapma):** Spec "tek dosya" diyordu; veriyi ayrı `map-data.js` dosyasında tutuyorum. Sebep: ~150 KB'lık üretilmiş path verisi `index.html` içine gömülünce dosya elle okunamaz/düzenlenemez hale geliyor. İki dosya da düz dosya — build adımı yok, `index.html`'e çift tıklayınca `file://` üzerinden çalışır. Klasik `<script src>` kullanılacak, `type="module"` **kullanılmayacak** (module `file://` üzerinde CORS'a takılır).

---

## Task 1: Harita verisi üretici

**Files:**
- Create: `tools/build_map_data.py`
- Read: `data/tr-cities.json`
- Output: `map-data.js`

- [ ] **Step 1: Scripti yaz**

```python
#!/usr/bin/env python3
"""GeoJSON (81 il) -> map-data.js : SVG path + il merkez koordinati."""
import json, math, os

SRC = os.path.join(os.path.dirname(__file__), "..", "data", "tr-cities.json")
OUT = os.path.join(os.path.dirname(__file__), "..", "map-data.js")

WIDTH = 1000.0          # SVG viewBox genisligi
PRECISION = 1           # path koordinat ondalik basamak sayisi

# Kaynak veride eski/kisa yazilan il adlari -> guncel resmi ad
NAME_FIXES = {
    "Afyon": "Afyonkarahisar",
    "Icel": "Mersin",
    "İçel": "Mersin",
    "Kmaras": "Kahramanmaraş",
    "Urfa": "Şanlıurfa",
}

def rings(geom):
    """Polygon ve MultiPolygon icin halka (ring) listesi dondurur."""
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    out = []
    for poly in geom["coordinates"]:
        out.extend(poly)
    return out

def ring_area_centroid(ring):
    """Bir halkanin isaretli alani ve agirlik merkezi (shoelace)."""
    a = cx = cy = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i][0], ring[i][1]
        x1, y1 = ring[(i + 1) % n][0], ring[(i + 1) % n][1]
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    a *= 0.5
    if abs(a) < 1e-12:                       # dejenere halka: nokta ortalamasi
        return 0.0, (sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n)
    return abs(a), (cx / (6 * a), cy / (6 * a))

def centroid(geom):
    """Ilin en buyuk halkasinin agirlik merkezi -> (lon, lat)."""
    best_area, best_c = -1.0, None
    for ring in rings(geom):
        area, c = ring_area_centroid(ring)
        if area > best_area:
            best_area, best_c = area, c
    return best_c

def main():
    with open(SRC, encoding="utf-8") as fh:
        data = json.load(fh)
    features = data["features"]

    # 1) Projeksiyon parametreleri: tum noktalarin sinirlarindan hesaplanir
    all_pts = [p for f in features for r in rings(f["geometry"]) for p in r]
    lons = [p[0] for p in all_pts]
    lats = [p[1] for p in all_pts]
    lon0, lon1 = min(lons), max(lons)
    lat0, lat1 = min(lats), max(lats)
    # Esdikdortgen projeksiyon + orta enlem duzeltmesi (Turkiye olceginde yeterli)
    k = math.cos(math.radians((lat0 + lat1) / 2))
    scale = WIDTH / ((lon1 - lon0) * k)
    height = (lat1 - lat0) * scale

    def project(lon, lat):
        x = (lon - lon0) * k * scale
        y = (lat1 - lat) * scale           # SVG'de y asagi dogru artar
        return round(x, PRECISION), round(y, PRECISION)

    provinces = []
    for f in features:
        parts = []
        for ring in rings(f["geometry"]):
            pts = [project(p[0], p[1]) for p in ring]
            # ardisik ayni noktalari at (yuvarlama sonrasi cogu tekrar eder)
            dedup = [pts[0]]
            for pt in pts[1:]:
                if pt != dedup[-1]:
                    dedup.append(pt)
            if len(dedup) < 3:
                continue
            parts.append("M" + "L".join(f"{x} {y}" for x, y in dedup) + "Z")
        raw_name = f["properties"]["name"]
        clon, clat = centroid(f["geometry"])
        provinces.append({
            "name": NAME_FIXES.get(raw_name, raw_name),
            "path": "".join(parts),
            "lat": round(clat, 4),
            "lon": round(clon, 4),
        })

    provinces.sort(key=lambda p: p["name"])

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("// Uretilmis dosya - elle duzenlemeyin.\n")
        fh.write("// Kaynak: data/tr-cities.json | Uretici: tools/build_map_data.py\n")
        fh.write(f"window.TR_VIEWBOX = '0 0 {round(WIDTH,1)} {round(height,1)}';\n")
        fh.write("window.TR_PROVINCES = ")
        json.dump(provinces, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write(";\n")

    print(f"{len(provinces)} il yazildi -> {os.path.abspath(OUT)}")
    print(f"viewBox: 0 0 {round(WIDTH,1)} {round(height,1)}")

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Çalıştır**

Run: `python3 tools/build_map_data.py`
Expected: `81 il yazildi -> .../map-data.js` ve bir viewBox satırı.

- [ ] **Step 3: Çıktıyı doğrula**

Run:
```bash
python3 - <<'PY'
import json, re, os
src = open("map-data.js", encoding="utf-8").read()
data = json.loads(re.search(r"window\.TR_PROVINCES = (\[.*\]);", src, re.S).group(1))
assert len(data) == 81, f"il sayisi {len(data)}"
assert all(p["path"].startswith("M") and p["path"].endswith("Z") for p in data), "bozuk path"
assert all(len(p["path"]) > 50 for p in data), "cok kisa path var"
bad = [p["name"] for p in data if not (35.8 <= p["lat"] <= 42.2 and 25.6 <= p["lon"] <= 45.0)]
assert not bad, f"sinir disi centroid: {bad}"
assert len({p["name"] for p in data}) == 81, "tekrarlayan il adi"
print("OK 81 il, path'ler saglam, centroid'ler sinir icinde")
print("dosya boyutu:", round(os.path.getsize("map-data.js")/1024, 1), "KB")
PY
```
Expected: `OK 81 il, ...` ve boyut satırı. Boyut 250 KB'ı aşarsa `PRECISION` değişmeden kalır ama `WIDTH` düşürülür (path sayıları kısalır); boyut kabul edilebilir düzeyde ise dokunulmaz.

---

## Task 2: Sayfa iskeleti ve haritanın çizilmesi

**Files:**
- Create: `index.html`

- [ ] **Step 1: `index.html`'i yaz — layout, stil, harita render**

Yapı: üstte başlık + mod sekmeleri + arama; solda `<svg id="map">`; sağda detay paneli ve sıralama paneli; en üstte gizli bir hata şeridi.

Harita render mantığı — `TR_PROVINCES` üzerinden il başına bir `<path>`:

```js
const svg = document.getElementById('map');
svg.setAttribute('viewBox', window.TR_VIEWBOX);
const paths = new Map();                       // il adi -> <path> elementi
for (const p of window.TR_PROVINCES) {
  const el = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  el.setAttribute('d', p.path);
  el.setAttribute('class', 'province');
  el.dataset.name = p.name;
  svg.appendChild(el);
  paths.set(p.name, el);
}
```

Başlangıç dolgusu CSS'ten gri (`.province { fill: #2a3040; stroke: #0f1320; stroke-width: 0.8 }`), hover'da `stroke` vurgusu. Koyu tema: sayfa arka planı `#0f1320`, metin `#e8ecf4`.

- [ ] **Step 2: Tarayıcıda aç ve haritayı gör**

Run: `open index.html`
Expected: Türkiye'nin tanınabilir şekli, 81 il gri, sınırlar ayrık. İller üst üste binmiyor, harita ters/yan dönmüş değil.

Şekil bozuksa: `project()` içindeki `y` hesabı (`lat1 - lat`) ve `k` çarpanı kontrol edilir — bunlar yön ve en/boy oranından sorumlu tek yer.

---

## Task 3: Hava verisi katmanı

**Files:**
- Modify: `index.html`

- [ ] **Step 1: `loadWeather` fonksiyonunu ekle**

```js
const API = 'https://api.open-meteo.com/v1/forecast';

// Donen dizi, gonderilen koordinat sirasiyla ayni sirada gelir.
// Eslemede il ADI kullanilmaz - sira (index) kullanilir.
async function loadWeather(provinces) {
  const params = new URLSearchParams({
    latitude: provinces.map(p => p.lat).join(','),
    longitude: provinces.map(p => p.lon).join(','),
    current: 'temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code',
    daily: 'temperature_2m_max,temperature_2m_min,precipitation_sum,' +
           'precipitation_probability_max,wind_speed_10m_max,weather_code',
    forecast_days: '7',
    timezone: 'Europe/Istanbul',
  });
  const res = await fetch(`${API}?${params}`);
  if (!res.ok) throw new Error(`API ${res.status}`);
  const raw = await res.json();
  const list = Array.isArray(raw) ? raw : [raw];
  if (list.length !== provinces.length) {
    // Kaydirilmis veri yanlis ile baglanir - hic gostermemek daha iyi.
    throw new Error(`beklenen ${provinces.length} sonuc, gelen ${list.length}`);
  }
  const out = new Map();
  list.forEach((r, i) => {
    const c = r.current, d = r.daily;
    out.set(provinces[i].name, {
      temp: c.temperature_2m,
      humidity: c.relative_humidity_2m,
      precip: c.precipitation,
      wind: c.wind_speed_10m,
      code: c.weather_code,
      daily: d.time.map((t, j) => ({
        date: t,
        max: d.temperature_2m_max[j],
        min: d.temperature_2m_min[j],
        precipSum: d.precipitation_sum[j],
        precipProb: d.precipitation_probability_max[j],
        windMax: d.wind_speed_10m_max[j],
        code: d.weather_code[j],
      })),
    });
  });
  return out;
}
```

- [ ] **Step 2: State ve açılış akışını ekle**

```js
const state = { mode: 'temp', weather: null, selected: null, hovered: null, search: '', error: null };

async function init() {
  renderMap();                 // harita hemen cizilir, veriyi beklemez
  await refresh();
}

async function refresh() {
  state.error = null;
  renderError();
  try {
    state.weather = await loadWeather(window.TR_PROVINCES);
  } catch (err) {
    state.error = err.message;
    state.weather = null;
  }
  renderColors(); renderRanking(); renderDetail(); renderError();
}
```

- [ ] **Step 3: Verinin geldiğini doğrula**

Sayfayı aç, konsolda: `state.weather.get('Ankara')`
Expected: `temp`, `humidity`, `precip`, `wind` sayısal değerler ve 7 elemanlı `daily` dizisi.

---

## Task 4: Renklendirme, modlar ve lejant

**Files:**
- Modify: `index.html`

- [ ] **Step 1: Mod tanımlarını ve renk skalalarını ekle**

Sabit eşikler — renk gün içinde aynı anlamı korusun diye veriye göre dinamik değil:

```js
const MODES = {
  temp:  { label: 'Sıcaklık', unit: '°C',   value: w => w.temp,
           stops: [[-10,'#3b4cc0'],[0,'#6788ee'],[10,'#9abbff'],[20,'#f7b89c'],[30,'#e8765c'],[40,'#b40426']] },
  rain:  { label: 'Yağış',    unit: 'mm',   value: w => w.precip,
           stops: [[0,'#1b2233'],[1,'#2c5985'],[5,'#3a86c8'],[15,'#5fb0e5'],[30,'#a8dcff']] },
  wind:  { label: 'Rüzgar',   unit: 'km/s', value: w => w.wind,
           stops: [[0,'#221b33'],[10,'#4a2f7a'],[20,'#7048a8'],[35,'#9c72d4'],[50,'#c9a8f0']] },
};

function colorFor(mode, v) {
  if (v == null || Number.isNaN(v)) return null;      // null -> gri, "veri yok"
  const s = MODES[mode].stops;
  if (v <= s[0][0]) return s[0][1];
  if (v >= s[s.length-1][0]) return s[s.length-1][1];
  for (let i = 0; i < s.length - 1; i++) {
    if (v <= s[i+1][0]) {
      const t = (v - s[i][0]) / (s[i+1][0] - s[i][0]);
      return mix(s[i][1], s[i+1][1], t);
    }
  }
  return s[s.length-1][1];
}

function mix(a, b, t) {                                // #rrggbb arasi dogrusal karisim
  const p = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16));
  const [r1,g1,b1] = p(a), [r2,g2,b2] = p(b);
  const c = (x,y) => Math.round(x + (y-x)*t).toString(16).padStart(2,'0');
  return `#${c(r1,r2)}${c(g1,g2)}${c(b1,b2)}`;
}
```

- [ ] **Step 2: `renderColors` ve lejantı ekle**

```js
function renderColors() {
  for (const [name, el] of paths) {
    const w = state.weather?.get(name);
    const col = w ? colorFor(state.mode, MODES[state.mode].value(w)) : null;
    el.style.fill = col || '';                    // bos -> CSS'teki gri
    el.classList.toggle('nodata', !col);
  }
  renderLegend();
}
```

Lejant, aktif modun `stops` dizisinden üretilir: renk kutusu + eşik değeri + birim.

- [ ] **Step 3: Mod sekmelerini bağla**

```js
document.querySelectorAll('[data-mode]').forEach(btn => {
  btn.onclick = () => {
    state.mode = btn.dataset.mode;
    document.querySelectorAll('[data-mode]').forEach(b =>
      b.classList.toggle('active', b === btn));
    renderColors(); renderRanking(); renderDetail();
  };
});
```

- [ ] **Step 4: Doğrula**

Sayfayı aç, üç sekmeye tek tek bas.
Expected: Harita renkleri ve lejant her modda değişiyor, ağ sekmesinde **yeni istek atılmıyor** (tüm veri ilk istekte geldi).

---

## Task 5: Tooltip (hover)

**Files:**
- Modify: `index.html`

- [ ] **Step 1: Tooltip elementini ve hover işleyicisini ekle**

```js
const tip = document.getElementById('tooltip');

svg.addEventListener('mousemove', e => {
  const name = e.target.dataset?.name;
  if (!name) { tip.hidden = true; state.hovered = null; return; }
  state.hovered = name;
  const w = state.weather?.get(name);
  tip.innerHTML = w
    ? `<strong>${name}</strong>
       <span>${w.temp}°C</span><span>Nem ${w.humidity}%</span>
       <span>Yağış ${w.precip} mm</span><span>Rüzgar ${w.wind} km/s</span>`
    : `<strong>${name}</strong><span class="muted">veri yok</span>`;
  tip.hidden = false;
  tip.style.left = (e.clientX + 14) + 'px';
  tip.style.top  = (e.clientY + 14) + 'px';
});
svg.addEventListener('mouseleave', () => { tip.hidden = true; state.hovered = null; });
```

Tooltip `position: fixed`, `pointer-events: none` — imleci engellemesin. Sağ/alt kenara yakınken imlecin diğer tarafına geçer (`clientX + tipWidth > innerWidth` kontrolü).

- [ ] **Step 2: Doğrula**

Birkaç ilin üstüne gel.
Expected: Doğru il adı, dört değer birlikte, tooltip ekran dışına taşmıyor, iller arası geçişte takılmıyor.

---

## Task 6: Detay paneli (7 günlük tahmin)

**Files:**
- Modify: `index.html`

- [ ] **Step 1: Hava kodu → ikon/açıklama eşlemesini ekle**

```js
// WMO weather code -> [ikon, aciklama]
function describe(code) {
  if (code === 0) return ['☀️', 'Açık'];
  if (code <= 2)  return ['🌤️', 'Parçalı bulutlu'];
  if (code === 3) return ['☁️', 'Bulutlu'];
  if (code <= 48) return ['🌫️', 'Puslu'];
  if (code <= 57) return ['🌦️', 'Çisenti'];
  if (code <= 67) return ['🌧️', 'Yağmurlu'];
  if (code <= 77) return ['🌨️', 'Karlı'];
  if (code <= 82) return ['🌧️', 'Sağanak'];
  if (code <= 86) return ['🌨️', 'Kar sağanağı'];
  return ['⛈️', 'Gök gürültülü'];
}
```

- [ ] **Step 2: Tıklama ve `renderDetail`'i ekle**

```js
svg.addEventListener('click', e => {
  const name = e.target.dataset?.name;
  if (name) selectProvince(name);
});

function selectProvince(name) {
  state.selected = name;
  for (const [n, el] of paths) el.classList.toggle('selected', n === name);
  renderDetail();
}

function renderDetail() {
  const box = document.getElementById('detail');
  if (!state.selected) {
    box.innerHTML = '<p class="muted">Haritadan bir il seçin.</p>';
    return;
  }
  const w = state.weather?.get(state.selected);
  if (!w) {
    box.innerHTML = `<h2>${state.selected}</h2><p class="muted">Bu il için veri yok.</p>`;
    return;
  }
  const [icon, desc] = describe(w.code);
  const days = w.daily.map((d, i) => {
    const [ic] = describe(d.code);
    const label = i === 0 ? 'Bugün'
      : new Date(d.date + 'T00:00:00').toLocaleDateString('tr-TR', { weekday: 'long' });
    return `<li><span class="day">${label}</span><span>${ic}</span>
            <span class="hi">${d.max}°</span><span class="lo">${d.min}°</span>
            <span class="muted">%${d.precipProb ?? 0}</span>
            <span class="muted">${d.windMax} km/s</span></li>`;
  }).join('');
  box.innerHTML = `
    <h2>${state.selected}</h2>
    <div class="now"><span class="icon">${icon}</span>
      <span class="temp">${w.temp}°C</span><span class="desc">${desc}</span></div>
    <div class="now-grid">
      <div>Nem<b>${w.humidity}%</b></div>
      <div>Yağış<b>${w.precip} mm</b></div>
      <div>Rüzgar<b>${w.wind} km/s</b></div>
    </div>
    <h3>7 günlük tahmin</h3><ul class="forecast">${days}</ul>`;
}
```

- [ ] **Step 3: Doğrula**

Birkaç ile tıkla.
Expected: Panel o ilin adıyla açılıyor, ilk satır "Bugün", toplam 7 satır, gün adları Türkçe, seçili il haritada vurgulu.

---

## Task 7: İl arama

**Files:**
- Modify: `index.html`

- [ ] **Step 1: Arama kutusunu ve filtrelemeyi ekle**

```js
const input = document.getElementById('search');
const results = document.getElementById('search-results');

// Turkce karakterleri normalize et: "istanbul" yazinca "İstanbul" bulunsun
const fold = s => s.toLocaleLowerCase('tr')
  .replace(/ı/g,'i').replace(/ş/g,'s').replace(/ğ/g,'g')
  .replace(/ü/g,'u').replace(/ö/g,'o').replace(/ç/g,'c');

input.addEventListener('input', () => {
  const q = fold(input.value.trim());
  results.innerHTML = '';
  if (!q) { results.hidden = true; return; }
  const hits = window.TR_PROVINCES.filter(p => fold(p.name).includes(q)).slice(0, 8);
  if (!hits.length) { results.hidden = true; return; }
  for (const p of hits) {
    const li = document.createElement('li');
    li.textContent = p.name;
    li.onclick = () => {
      selectProvince(p.name);
      input.value = ''; results.hidden = true;
    };
    results.appendChild(li);
  }
  results.hidden = false;
});

// Enter ilk sonucu secer
input.addEventListener('keydown', e => {
  if (e.key === 'Enter' && results.firstChild) results.firstChild.click();
  if (e.key === 'Escape') { input.value = ''; results.hidden = true; }
});
```

- [ ] **Step 2: Doğrula**

`istanbul`, `IZMIR`, `sanli` yaz.
Expected: Üçü de sırasıyla İstanbul, İzmir, Şanlıurfa'yı buluyor (büyük/küçük harf ve Türkçe karakter fark etmiyor). Seçince panel açılıyor ve harita vurgulanıyor.

---

## Task 8: Sıralama paneli (en sıcak / en soğuk)

**Files:**
- Modify: `index.html`

- [ ] **Step 1: `renderRanking`'i ekle**

Aktif moda göre ilk 5 / son 5. Sıcaklıkta "en sıcak/en soğuk", yağışta "en yağışlı/en kurak", rüzgarda "en rüzgarlı/en sakin".

```js
const RANK_LABELS = {
  temp: ['En sıcak', 'En soğuk'],
  rain: ['En yağışlı', 'En kurak'],
  wind: ['En rüzgarlı', 'En sakin'],
};

function renderRanking() {
  const box = document.getElementById('ranking');
  if (!state.weather) { box.innerHTML = ''; return; }
  const m = MODES[state.mode];
  const rows = window.TR_PROVINCES
    .map(p => ({ name: p.name, v: m.value(state.weather.get(p.name) || {}) }))
    .filter(r => r.v != null && !Number.isNaN(r.v))
    .sort((a, b) => b.v - a.v);
  const [hiLabel, loLabel] = RANK_LABELS[state.mode];
  const list = rows => rows.map(r =>
    `<li data-name="${r.name}"><span>${r.name}</span><b>${r.v}${m.unit}</b></li>`).join('');
  box.innerHTML = `
    <div class="rank"><h4>${hiLabel}</h4><ol>${list(rows.slice(0, 5))}</ol></div>
    <div class="rank"><h4>${loLabel}</h4><ol>${list(rows.slice(-5).reverse())}</ol></div>`;
  box.querySelectorAll('li').forEach(li =>
    li.onclick = () => selectProvince(li.dataset.name));
}
```

- [ ] **Step 2: Doğrula**

Expected: Her modda 5+5 il listeleniyor, başlıklar moda göre değişiyor, satıra tıklayınca o ilin paneli açılıyor. Sıralama mantıklı (en sıcak listesindeki değerler en soğuk listesindekilerden büyük).

---

## Task 9: Hata durumu ve tekrar deneme

**Files:**
- Modify: `index.html`

- [ ] **Step 1: Hata şeridini ekle**

```js
function renderError() {
  const bar = document.getElementById('error-bar');
  if (!state.error) { bar.hidden = true; return; }
  bar.innerHTML = `<span>Hava verisi alınamadı (${state.error}).</span>
                   <button id="retry">Tekrar dene</button>`;
  bar.hidden = false;
  document.getElementById('retry').onclick = () => {
    document.getElementById('retry').disabled = true;
    refresh();
  };
}
```

- [ ] **Step 2: Doğrula**

Wi-Fi'ı kapat → sayfayı yenile.
Expected: Harita gri çiziliyor (boş ekran değil), üstte hata şeridi + "Tekrar dene" var. Wi-Fi'ı aç → butona bas → harita renkleniyor, şerit kayboluyor.

---

## Task 10: Bitirme kontrolü

- [ ] **Step 1: Uçtan uca elle geçiş**

Kontrol listesi (spec'teki Doğrulama bölümünün karşılığı):
- [ ] Harita 81 ille eksiksiz çiziliyor, şekil tanınabilir
- [ ] Hover doğru ili ve dört değeri gösteriyor
- [ ] Tıklama 7 günlük paneli açıyor, ilk gün "Bugün"
- [ ] Üç mod arasında geçişte renk + lejant + sıralama başlıkları değişiyor, yeni ağ isteği yok
- [ ] Arama Türkçe karakterden bağımsız çalışıyor
- [ ] Sıralama paneli satırları tıklanabilir
- [ ] İnternet yokken hata şeridi + tekrar dene çalışıyor
- [ ] Tarayıcı konsolunda hata/uyarı yok
- [ ] Dar pencerede (≈900px) layout kırılmıyor, panel haritanın altına iniyor

- [ ] **Step 2: `README.md` yaz**

Ne olduğu, nasıl açılacağı (`index.html`'e çift tıkla), veri kaynağı (Open-Meteo, anahtar gerekmez), `map-data.js`'in üretilmiş dosya olduğu ve yeniden üretme komutu (`python3 tools/build_map_data.py`).

---

## Self-Review Notları

**Spec kapsamı:** Spec'in her maddesi bir göreve bağlı — harita (T1–T2), veri katmanı (T3), renklendirme + modlar + lejant (T4), hover (T5), 7 gün paneli (T6), arama (T7), sıralama (T8), hata durumları (T9), doğrulama (T10).

**Spec'ten iki bilinçli sapma:**
1. **Gruplara bölme (chunking) çıkarıldı.** Tek istekte 81 il ölçüldü ve çalışıyor (URL 1924 karakter). Gerçekleşmeyen bir riske karşı kod yazmak YAGNI.
2. **Veri ayrı dosyada** (`map-data.js`), spec'teki tek dosya yerine. Sebep yukarıda "Dosya Yapısı" bölümünde.

**Test yaklaşımı:** Otomatik test altyapısı kapsam dışı (spec'te gerekçelendirildi). Bunun yerine Task 1'de üretilen verinin makine tarafından doğrulandığı gerçek bir kontrol scripti var; arayüz tarafı her görevin sonunda elle doğrulanıyor. Bu bilinçli bir takas — kalıcı bir üründe otomatik test yazılırdı.

**Tutarlılık:** `state`, `paths`, `MODES`, `colorFor`, `renderColors`, `renderDetail`, `renderRanking`, `renderError`, `renderLegend`, `selectProvince`, `loadWeather`, `describe`, `fold`, `mix` — her biri tek yerde tanımlanıp sonraki görevlerde aynı adla kullanılıyor. `MODES[mode].value(w)` imzası T4, T8'de aynı.
