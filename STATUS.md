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

## F-03 bağımlılık kilidi — 2026-12-10

- `contracts/requirements.in` çapraz-platform kaynak gereksinim girdisidir; doğrudan ve geçişli paket sürümleri sabittir.
- `contracts/requirements.txt` GitHub Actions Ubuntu 24.04 x86_64 / CPython 3.11 ve 3.14 hedefi için doğrulanmış SHA-256 wheel hash'lerini içerir; Python 3.11'de `referencing` tarafından istenen `typing-extensions` da tam sürüm/hash ile kilitlenmiştir.
- İki CI kurulum noktası `--require-hashes` kullanır; farklı yerel platformlarda `requirements.in` kaynak girdisi kullanılır.

## Güncel GitHub koruması — 2026-12-09

- Ruleset: `protect-main` (ID `29131508`), enforcement `active`.
- Hedef: varsayılan dal `main`.
- Bypass listesi boş (`bypass_actors: []`; current user bypass: never).
- Birleştirme yalnızca PR ile; `quality-gate` zorunlu status check ve dal güncelliği şartı aktif.
- Dal silme ve force-push engelli.
- İzin verilen tek merge yöntemi: `squash`.
- Bu kayıt GitHub Ruleset API yanıtıyla 2026-12-09 tarihinde doğrulandı. Yukarıdaki başlangıç bölümü tarihsel durumdur, güncel korumayı temsil etmez.

## Pilot 1 öncesi mimari zorunluluk

Güvenilir CI/quality-gate kaynağı, PR'ın değiştiremediği ayrı ve sabitlenmiş bir güven kaynağına taşınmalıdır. Bu çalışma **Pilot 1 başlamadan önce tamamlanması gereken mimari zorunluluktur** (F-06). Bu PR düzeltme görevinin kapsamında kalite kapısını yeniden tasarlamak yoktur.

## PR #1 bağımsız denetim ve kanıt notu

- Gemini bağımsız AUDIT raporu 2026-12-09 tarihinde PR HEAD `5007ef3...` için `ŞARTLI` kararıyla teslim edildi.
- F-01–F-05 ve F-08 düzeltmeleri mevcut PR dalında yürütülür; yeni HEAD için CI ve bağımsız delta AUDIT yeniden gerekir.
- F-07 kapsamında denetçinin erişemediği CI logları, artifact içeriği ve Ruleset bypass listesi ayrı GitHub bağlantısı üzerinden doğrudan doğrulandı. Bu doğrulama yalnızca denetlenen eski HEAD'e aittir; yeni HEAD kanıtı yerine geçmez.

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
1. 2.1.2 tam kaynak paketi ve v0.2 ZIP içeriğini kayıpsız yükle; envanter/hash kaydet.
2. Pilot hedeflerini PATRON seçer; Pilot 1 ve Pilot 2 farklı teknoloji yığınlarında gerçek tüketici projelerde uygulanır.
3. Komut adaptörünü en az iki teknoloji yığınında doğrula.
4. F-06 kapsamında güvenilir CI/quality-gate kaynağını PR tarafından değiştirilemeyen ayrı bir güven kaynağına taşı; Pilot 1 başlamadan tamamla.
5. Gerçek pilotlar ve kaynak kurtarma tamamlanmadan 1.0 yayımlama.

10/10, üretime hazır veya tam bağımsız denetim iddiası yoktur. Şema doğrulaması kaynak kökenini/branch protection'ı; CI başarısı canlı sistemi kanıtlamaz.
