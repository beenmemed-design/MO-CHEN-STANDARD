# MO CHEN STANDARD — Durum Kaydı

**Tarih:** 2026-12-08 | **Sürüm:** 0.1.0-mvp-draft
**Depo:** beenmemed-design/MO-CHEN-STANDARD
**Dal:** codex/bootstrap-moch-en-mvp-20261208
**Base:** 0bd4dcba7643980f43a287a5a26430a1eaad3c42

## PATRON kararları
- Karar 4-A: PR #1 için tek seferlik kuruluş denetimi istisnası onaylandı. Yalnız bu PR'a uygulanır; Base SHA'da bulunmayan kural geriye dönük varmış gibi gösterilemez. Ayrıntı: decisions/ADR-0002-bootstrap-exception-and-protected-paths.md
- Karar 5-A: Korumalı dosya alanları belirlendi; değişiklikler açık PATRON ön onayı, Base SHA diff incelemesi, CI kanıtı ve PATRON merge kararı gerektirir.
- Bu kararlar merge yetkisi değildir; PR #1 açık kalır.

## Bağımsızlık sınırı
- MO CHEN STANDARD, belirli bir tüketici projeye, depoya, ürüne veya teknoloji yığınına bağlı değildir.
- Pilot hedefini PATRON seçer; tüketici projelerin kaynak kodu, mimarisi, yapılandırması ve proje kuralları CORE'a taşınmaz.
- Tarihsel kuruluş danışman incelemesi, incelemenin kaynak bağlamını koruyan arşiv kaydıdır; normatif standart, adaptör davranışı veya çalışma zamanı bağımlılığı değildir.

## Başlangıçta doğrulanan GitHub durumu
- Depo Public, varsayılan dal main.
- Main başlangıç commit'i 0bd4dcba7643980f43a287a5a26430a1eaad3c42.
- Önceki API kontrolünde main protected=false / protection.enabled=false döndü.
- Rulesets koleksiyonu önceki kontrolde boş raporlanmıştı.
- GitHub bağlantısında Ruleset oluşturma/güncelleme aracı bulunmadığından koruma ayarı bu oturumda etkinleştirilmedi.
- Çalışma main'i değiştirmemek için ayrı dalda yürütülüyor.

## Kaynak kurtarma
- 2.1.1'in 18 dosyalık tam metin paketi konuşma arşivinde mevcut; depoya aktarılmadı.
- 2.1.2 için değişiklik raporu mevcut; kayıpsız 18 dosyalık tam paket doğrulanmadı.
- v0.2 ZIP çalışma arşivinde; GitHub draft-v0.2 alanında yalnız README yönergesi var.
- Kaynak paketler tamamlanmış gibi gösterilmez ve yeni MVP ile sessizce birleştirilmez.

## CI kanıtı
- Hareketli PR HEAD ve CI Run numaraları bu dosyada kopyalanmaz; güncel CI durumu PR #1'in GitHub Checks/Actions kayıtlarından tam HEAD SHA ile doğrulanır.
- PR #1: https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/1
- Her yeni commit önceki HEAD'e ait CI ve AUDIT kanıtlarını geçersiz kılar.

## PR #1 danışman incelemesinden sonra uygulanan düzeltmeler
- Boş test/audit check listeleri, sahte GEÇTİ ve kanıtsız failure semantiği sıkılaştırıldı.
- PATRON KARARI GEREKLİ, audit decision enum'undan ayrı requiresPatronDecision alanına taşındı.
- K2 kapsamında CI/workflow/dependency/test config/verify script diff denetimi zorunlu hale getirildi.
- CI'a secret scan, lint, dependency audit, sabit Python runtime ve gerçek test-summary üretimi eklendi.
- Test-summary ve audit şemaları provider-neutral event/revision dili ve 40/64 karakter Git object id biçimini destekleyecek şekilde güncellendi.
- Node/Python stack adaptörleri, Claude PATRON EDITOR yönergesi ve PATRON için 5 cümlelik plan özeti eklendi.
- Node adaptöründeki örnekler belirli bir ürün veya depoya bağlanmayacak şekilde genelleştirildi; E2E runner'ı proje içinde gerçekten seçilmiş araçla eşlenir.
- Pilot proje seçimi PATRON'a bırakıldı; standartta belirli tüketici depo adı veya proje şartı tutulmaz.

## Açık işler
1. En son PR HEAD için CI özetini, gerçek commit ebeveynlerini ve artefaktı GitHub üzerinden doğrula.
2. PR #1 kuruluş istisnası kapsamında katkı vermemiş bağımsız inceleyici bul; inceleme Base'de olmayan kuralları geriye dönük varsaymasın.
3. Main için GitHub Ruleset/branch protection PATRON tarafından etkinleştirilsin: PR zorunlu, quality-gate required, force-push/deletion engeli.
4. Ruleset etkinliğini API/ayar ekranından doğrula.
5. 2.1.2 tam kaynak paketi ve v0.2 ZIP içeriğini kayıpsız yükle; envanter/hash kaydet.
6. PATRON'un seçeceği ilk tüketici projede yalnızca açıkça onayladığı düşük riskli pilot görevi uygula.
7. Komut adaptörünü en az iki teknoloji yığınında dene.
8. Güvenilir CI'ı ileride ayrı sabitlenmiş güven kaynağına taşı.
9. Pilot tamamlanmadan 1.0 yayımlama.

10/10, üretime hazır veya tam bağımsız denetim iddiası yoktur. Şema doğrulaması kaynak kökenini/branch protection'ı; CI başarısı canlı sistemi kanıtlamaz.
