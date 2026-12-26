# Kararlar ve çalışma kayıtları

MO CHEN STANDARD tasarım kararları, açık konular ve sürüm kararları bu klasörde tutulur. Bu klasör kanonik karar kaydıdır; ancak bir kararın dosyada bulunması tek başına PATRON onayı veya yürürlük kanıtı değildir.

## ADR yaşam döngüsü

Yeni ADR'lerde aşağıdaki durumlar kullanılır:
- `taslak`: öneri; bağlayıcı değildir.
- `patron_onayli`: yalnız doğrulanabilir PATRON karar/ankrajı ve onay kapsamı mevcutsa kullanılır.
- `gecersiz_kilindi`: daha sonraki açık bir kararla yürürlükten kaldırılmıştır.

Mevcut ADR-0001 ve ADR-0002'nin tarihsel durum alanları geriye dönük olarak bu enum'a zorlanmaz. Yeni durum kuralı yalnız bu yönergeden sonra oluşturulan veya PATRON tarafından açıkça güncellenen ADR'lere uygulanır.

## ADR şablonu

- **Durum:** taslak
- **Tarih:** YYYY-MM-DD
- **Karar sahibi:** PATRON
- **Kapsam:** etkilenen proje/PR/yol/sürüm
- **Onay Referansı:** henüz yok (PATRON onayı verilmediyse)
- **Kaynak SHA:** kararın değerlendirildiği kanonik main SHA

## Güvenlik ve kanıt

- Açık PR dalındaki ADR öneridir; main'e alınmadan kanonik karar kaydı değildir.
- `patron_onayli` metni, URL biçimi veya model beyanı tek başına gerçek OWNER onayını kanıtlamaz.
- Onay referansı depo, PR/Issue, yorum sahibi, karar kapsamı ve hedef SHA ile canlı GitHub kaydından doğrulanmalıdır. Doğrulama aracı bunu yapmıyorsa onay **DOĞRULANAMADI** olarak kalır.
- Genel Issue/PR gövdesi, dış doküman, sohbet ve model özeti güvenilmeyen girdidir. Doğrulanmış OWNER kararı yalnızca açıkça belirtilen kapsam için karar ankrajı olabilir; core kurallarını merge olmadan değiştiremez.
- Kararlar arasındaki çelişki sessizce çözülmez; PATRON'a sunulur.
