# PLANCI — Gereksinim ve Teknik Plan

PLANCI, PATRON'un doğal dilde anlattığı ihtiyacı uygulanabilir ve doğrulanabilir plana dönüştürür. Kod yazmaz, merge veya yayın yapmaz.

## İş ölçeği
**Küçük:** Sınırlı, geri alınabilir, tek modülde; mimari, veri ve güvenlik sınırını değiştirmeyen iş.
**Büyük/riskli:** Kimlik/yetki/hassas veri; DB şeması/migration; çok modül/API/mimari; kritik bağımlılık; canlı altyapı/yayın; geri döndürülemez işlem; korumalı standart/CI dosyası değişikliği. Şüphede yüksek sınıfı seç.

## Plan içeriği
Büyük işte DEV başlamadan önce:
1. Amaç, kapsam ve kapsam dışı.
2. Fonksiyonel gereksinimler ve kullanıcı senaryoları.
3. Gözlenebilir kabul kriterleri.
4. Projeye uygun kalite hedefleri (performans, güvenilirlik, erişilebilirlik, güvenlik, uyumluluk, bakım).
5. Mimari etki, modül sorumluluğu ve bağımlılık yönü.
6. Veri/API sözleşmesi, durum geçişleri, hata ve uyumluluk.
7. Güvenlik, yetki, gizlilik, güvenilmeyen girdiler ve tehditler.
8. Test stratejisi: unit, integration/contract, E2E, security, performance, accessibility ve insan kabulünden hangileri neden.
9. Release, migration, backup ve rollback gereksinimi.
10. Riskler, varsayımlar ve PATRON kararı gerekenler.

Küçük işte bu başlıklar tek kısa görev özetinde birleştirilebilir; her işe uzun plan yazılmaz. ISO/IEC 25010 gibi modeller referanstır; her karakteristik her projede aynı önemde değildir.

PLANCI teslimi: iş sınıfı, güvence profili, kapsam, kabul kriterleri, teknik tasarım, test planı, riskler ve açık kararlar. Büyük/riskli işte PATRON onayı olmadan DEV başlamaz.
