# Projeler

Üç tek sayfalık uygulama. Hiçbirinde build adımı, sunucu, npm ya da API anahtarı yok.

Yayında: <https://bisevac.github.io/projeler/>

| Klasör | Proje | Kim |
|---|---|---|
| [`bis/`](bis/) | [Türkiye Hava Durumu Haritası](https://bisevac.github.io/projeler/bis/) — 81 ilin güncel havası, SVG harita üzerinde | Murat |
| [`bad/`](bad/) | [Dünya Okyanusları](https://bisevac.github.io/projeler/bad/) — döndürülebilir küre, 5 okyanus, 40 tür | Bade |
| [`den/`](den/) | [Ev Künyesi](https://bisevac.github.io/projeler/den/) — ölçekli ev çizimi, 11 parçanın künyesi | Deniz |

Her klasörün kendi README'si var; detaylar orada.

## Çalıştırma

İlgili klasördeki `index.html`'e çift tıkla. Hepsi `file://` üzerinden de açılır —
tek istisna hava durumu haritası, o Open-Meteo API'sine istek attığı için internet ister.
