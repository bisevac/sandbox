# Ev Künyesi

Ölçekli bir ev çizimi. Çizimdeki her parçanın üzerine gelince adı, ne işe yaradığı,
hangi malzemelerden yapıldığı ve nasıl üretildiği sağdaki künye panelinde açılır.

## Çalıştırma

`index.html`'e çift tıkla. Build adımı, sunucu, npm, API anahtarı yok — tek dosya.

## Neler var

- **İki görünüm** — sekmelerle geçiş: *Dış görünüm* (cephe, 6 parça) ve
  *İç mekân* (oturma odası, 7 parça).
- **11 künye kaydı** — çatı, baca, kapı, pencere, tuğla duvar, televizyon, koltuk,
  masa, sandalye, zemin, iç duvar. Her biri için işlev, malzeme listesi ve
  numaralı üretim adımları.
- **Hover / tıkla-sabitle** — imleç bir parçanın üzerindeyken künye takip eder;
  tıklayınca sabitlenir, `Esc` ile bırakılır.
- **Klavye erişimi** — `Tab` ile parçalar arasında gezinme, `Enter`/`Space` ile
  sabitleme.
- **Açık/koyu tema** — sistem temasını izler, `data-theme` ile de zorlanabilir.

## Kaynak

Bu sayfa önce bir Claude artifact'ı olarak yayınlandı:
<https://claude.ai/code/artifact/f5035740-5af8-4802-908e-9d75a575db38>

Buradaki `index.html`, o artifact'ın standalone hâli — artifact'ın iframe runtime
sarmalayıcısı çıkarıldı, düzgün bir `<head>` eklendi. İçerik (stil, SVG çizimler,
künye veritabanı, etkileşim) birebir aynı. Artifact'ta değişiklik yaparsan bu
dosya otomatik güncellenmez, ikisini elle senkron tutman gerekir.
