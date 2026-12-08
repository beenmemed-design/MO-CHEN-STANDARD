# MO CHEN — İlk Gerçek Pilot

Amaç: Standardın gerçek geliştirme/denetim sürecinde işe yaradığını kanıtlamak.

Pilotlar:
- AQC (all-queens-chess-v2): gerçek PR/CI tecrübesi.
- İkinci teknoloji: küçük Python aracı/servisi; teknoloji bağımsız komut arayüzü.

Aşamalar:
1. Proje belgeleri, branch kuralları, CI ve teknoloji komutlarını oku.
2. PATRON doğal dilde görev verir; PLANCI kabul kriteri ve risk planı çıkarır.
3. DEV görev dalında değişikliği ve testleri yapar, verify çalıştırır, PR açar.
4. CI test/quality kanıtı üretir; negatif örnekler kapıyı düşürür.
5. Farklı oturum/ajan gerçek Base/HEAD/Tested SHA ve diff'i denetler.
6. PATRON raporu değerlendirir ve merge kararını verir.
7. Release denemesi önce staging/yerel; canlı deploy yalnız açık PATRON izniyle.
8. Retrospektifte belge yükü, kaçan hata, rol karışıklığı, CI süresi ve PATRON iş yükü ölçülür.

Kabul:
- PATRON doğal dil ile işi başlatabilir.
- Rol sınırları korunur; DEV kendi PR'ını denetlemez/merge etmez.
- Kalite kontrolleri gerçek komutlara bağlıdır.
- Bozuk rapor ve SHA uyuşmazlığı reddedilir.
- CI, audit ve canlı kabul ayrı tutulur.
- En az bir negatif test yakalanır.
- Pilot tamamlanmadan 1.0 yayımlanmaz.
