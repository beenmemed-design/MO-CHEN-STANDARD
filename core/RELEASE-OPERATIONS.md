# RELEASE & OPERATIONS — Yayın ve İşletim

Merge, release, deploy ve canlıda doğru çalışma farklı aşamalardır. Release kapsamı proje güvence profiline göre belirlenir.

## Güvence profiline göre asgari yayın kanıtı
- **Light:** Sürüm/kapsam kaydı, ilgili unit veya smoke testleri, geri alma yolu ve PATRON kabulü. Staging yalnızca risk/ürün biçimi gerektiriyorsa.
- **Standard:** Build, unit ve uygulanabilir integration/contract/E2E, bağımlılık/gizli veri taraması, staging doğrulaması, migration/backup değerlendirmesi ve test edilmiş geri alma veya forward-fix planı.
- **High:** Standard'ın tümü; bağımsız AUDIT, ek güvenlik/tehdit incelemesi, performans ve dayanıklılık doğrulaması, backup/restore tatbikatı, aşamalı rollout/canary, alarm ve canlı sağlık kontrolleri, açık PATRON insan kabulü.

PLANCI hangi kontrolün uygulanmadığını ve neden N/A olduğunu plan üzerinde yazar. PATRON onayı olmadan profil düşürülmez; profil değişikliği gerekçe ve risk kabulüyle kaydedilir.

## Yayın öncesi
- PATRON kabul kriterleri ve release kapsamı doğrulanır.
- CI ve bağımsız denetim kanıtlarının release commit'ine uygulanabilirliği kontrol edilir.
- Sürüm, değişiklik kaydı, artifact kimliği ve bütünlük özeti kaydedilir.
- Gerçek sırlar repoya konmaz; yalnız değişken adları ve amaçları belgelenir.
- Migration, veri taşıma, dış servis ve uyumluluk etkileri değerlendirilir.
- Rollback tetikleyicisi ve yolu belirlenir.
- Yüksek riskte backup/restore planı ve sorumlu kişi doğrulanır.

## Migration ve rollback
Migration mümkün olduğunca geriye/ileri uyumlu tasarlanır. Geri alma garantisi yoksa restore veya ileri düzeltme stratejisi tanımlanır. Veri kaybı/geri alınamaz işlem PATRON'un açık kabulünü gerektirir. Deploy öncesi/sonrası sağlık ve veri kontrolleri belirlenir.

## Deploy ve canlı doğrulama
Hedef ortam ve sürüm açıkça belirtilir. Erişimler en az ayrıcalıkla sağlanır. Deploy sonucu gerçek artifact/sürümle ilişkilendirilir. Health check, kritik kullanıcı akışı, entegrasyon ve veri bütünlüğü kontrol edilir. Staging canlı ortamı kanıtlamaz. Canlı kontrol yapılmadıysa NOT_VERIFIED kalır.

## Operasyon
Risk ve ihtiyaca göre yapısal log, metrik, hata oranı, trace, alarm, sorumlu/eskalasyon ve incident kaydı bulunur. Loglar sır veya hassas veri içermez. Sır sızıntısında durdurma, revoke/rotate ve düzeltme uygulanır.

Checklist ve denetim raporu kanıttır; canlıya geçiş yetkisi PATRON'un açık onayındadır. Bakım, desteklenen sürüm, yedek geri yükleme tatbikatı, veri saklama/silme ve hizmetten kaldırma planlanır.
