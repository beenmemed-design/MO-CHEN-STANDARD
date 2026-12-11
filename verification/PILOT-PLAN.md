# MO CHEN — İlk Gerçek Pilot

Amaç: Standardın farklı projelerde gerçek geliştirme ve denetim süreçlerinde işe yaradığını kanıtlamak. Pilot hedefleri PATRON tarafından seçilir; belirli bir depo, ürün veya teknoloji bu standartta önceden zorunlu tutulmaz.

Pilotlar:
- **Pilot 1:** PATRON tarafından seçilecek mevcut bir yazılım projesi. Depo ve teknoloji seçimi bu planın dışında yapılır.
- **Pilot 2:** PATRON tarafından seçilecek, Pilot 1'den farklı bir teknoloji yığınında çalışan küçük bir proje/servis. Python zorunlu değildir.

Aşamalar:
1. Seçilen tüketici projenin belgelerini, dal koruma kurallarını, CI'ını ve mevcut teknoloji komutlarını oku.
2. PATRON doğal dilde işi verir; PLANCI kabul kriteri ve risk planı çıkarır.
3. DEV görev dalında değişikliği ve testleri yapar, verify çalıştırır ve PR açar.
4. CI gerçek test/quality kanıtı üretir; negatif örnekler kalite kapısını düşürür.
5. Farklı oturum/ajan gerçek Base/HEAD/Tested SHA ve diff'i denetler.
6. PATRON raporu değerlendirir ve merge kararını verir.
7. Release denemesi önce staging/yerel ortamda yapılır; canlı deploy yalnız açık PATRON izniyle yürütülür.
8. Retrospektifte belge yükü, kaçan hata, rol karışıklığı, CI süresi ve PATRON iş yükü ölçülür.

Kabul:
- PATRON doğal dil ile işi başlatabilir.
- Rol sınırları korunur; DEV kendi PR'ını denetlemez/merge etmez.
- Kalite kontrolleri gerçek komutlara bağlıdır.
- Bozuk rapor ve SHA uyuşmazlığı reddedilir.
- CI, audit ve canlı kabul ayrı tutulur.
- En az bir negatif test yakalanır.
- Farklı teknoloji yığınlarında uygulanabilirlik kanıtlanır.
- Pilot tamamlanmadan 1.0 yayımlanmaz.
