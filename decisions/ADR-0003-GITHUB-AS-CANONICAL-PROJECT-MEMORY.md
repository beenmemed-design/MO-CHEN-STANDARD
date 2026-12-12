# ADR-0003 — GitHub'ın Kanonik Proje Hafızası Olması

**Tarih:** 2026-12-12  
**Durum:** PATRON ilke onayı verdi; bu PR ile kalıcı kayda sunuldu. Yürürlük, PR kabulü ve main'e merge sonrasında oluşur.

## Bağlam
Uzun sohbetler, model bağlam sınırları ve farklı sağlayıcıların ayrı oturumları proje hedeflerinin, kararlarının ve durumunun kaybolmasına veya çelişmesine neden olabilir. Sohbet özeti kalıcı, denetlenebilir ve SHA ile sabitlenmiş kayıt değildir. Sağlayıcıdan bağımsız ortak hafıza gerekir.

## Karar
1. Her proje için PATRON'un belirlediği GitHub deposu veya proje hafızası deposu, kabul edilmiş proje bilgisinin kanonik kaynağıdır.
2. Kabul edilmiş hafıza korunan varsayılan dala merge edilmiş kayıtlardır. Açık PR ve taslak kayıt öneridir.
3. Bu depo MO CHEN STANDARD'ın kendi kurallarını/mimarisini tutar. Tüketici projelerin özel kodu, sırları ve müşteri verileri buraya taşınmaz.
4. Her yeni oturum sabitlenmiş main SHA üzerinden hafıza, anayasa, rol, durum, mimari, karar ve görev kanıtlarını yükler.
5. Her oturum yeni kararları, gerçek ilerlemeyi, kanıtları, açık konuları ve sıradaki eylemi GitHub kayıtlarına bırakır.
6. AUDITOR denetlenen PR'ın değiştirdiği talimatları değil güvenilir Base SHA kurallarını kullanır.
7. Sohbet ve model belleği yardımcı bağlamdır; GitHub kaydının yerine geçmez.

## Reddedilen alternatifler
- Sohbeti tek hafıza yapmak: taşınabilir, denetlenebilir ve SHA'ya bağlı değildir.
- Bütün projeleri tek merkezî depoda tutmak: proje izolasyonunu ve veri minimizasyonunu zayıflatır.
- Her şeyi STATUS'a koymak: karar, mimari, kanıt ve görev sahipliğini karıştırır.

## Sonuçlar
**Olumlu:** sağlayıcılar arası ortak bağlam; incelenebilir karar geçmişi; güvenilir oturum devri; eski kanıtların yeni SHA'ya uygulanmasının önlenmesi.

**Maliyet/risk:** oturum başında belge/kanıt yükleme; durum kaydının stale kalma riski; GitHub erişimi yoksa güncel bağlamın doğrulanamaması; public depoya hassas veri yazılması riski.

## Kabul ölçütleri
- AGENTS ve platform yönergeleri hafıza yüklemeyi zorunlu kılar.
- PROJECT-MEMORY ve mimari belge zorunlu dosyadır.
- Devir kaydı rol, kaynak SHA, kanıt, açık konu ve sonraki eylemi taşır.
- Negatif test zorunlu hafıza belgelerinden biri yoksa kalite kapısını düşürür.
- Yeni oturum sohbet geçmişi olmadan merge edilmiş proje kayıtlarından durumu yeniden kurabilir.