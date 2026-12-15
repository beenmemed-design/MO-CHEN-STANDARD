# MO CHEN — Proje Başlangıç Kartı

Bu zorunlu PATRON formu değildir. PATRON projeyi normal cümleleriyle anlatır; PLANCI bilgileri çıkarır ve yalnız önemli belirsizlikleri sorar.

PLANCI'nın anlaması gerekenler:
- Projenin amacı, kullanıcıları ve kritik akışları
- Mevcut depo/kod/veri ve teknoloji durumu
- Platform ve yayın ortamı
- Hassas veri, kimlik, ödeme veya dış servisler
- Başarı ölçütleri
- Depo görünürlüğü: public / private / sınırlı erişim
- Veri sınıfları: public / internal / confidential / personal / secret
- Hangi verinin hangi dosyaya yazılmasına izin verildiği ve saklama süresi

## Veri sınırları

- Public depoya yalnız yayımlanması uygun, gerekli ve gözden geçirilmiş bilgi yazılır.
- Token, parola, API anahtarı, özel anahtar, oturum çerezi, kurtarma kodu ve benzeri kimlik bilgileri hiçbir koşulda Markdown, issue, PR, log, test fixture veya commit'e yazılmaz.
- Kişisel veri, müşteri verisi, iş sırrı ve erişim bilgileri PATRON'un açık gereksinimi ve uygun erişim/koruma modeli olmadan depoya taşınmaz.
- Gitleaks bilinen secret desenlerini tarar; kişisel veri veya her tür iş sırrını tespit ettiği varsayılamaz. Bu alanlar insan incelemesi ve veri minimizasyonu gerektirir.
- Gerekli gizli değerler secret manager veya uygun platform secret store içinde tutulur; örneklerde yalnız sahte/anonim değer kullanılır.

## PLANCI'nın oluşturacağı proje kayıtları
- Gereksinim ve kabul kriterleri
- Mimari/modül sorumlulukları ve veri/API sözleşmeleri
- Kalite hedefleri
- Solo/multi-reviewer yönetişim ve light/standard/high güvence profili
- Teknoloji adaptörü ve gerçek doğrulama komutları
- Güvenlik, yedek, migration, release ve rollback ihtiyaçları
- Açık kararlar ve PATRON onayı

Kod başlamadan önce amaç, temel kullanıcı akışı, kabul ölçütü, repo/teknoloji, veri sınıfları ve risk anlaşılır olmalıdır. Büyük/riskli işte PATRON onaylı plan gerekir.
