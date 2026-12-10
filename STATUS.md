# MO CHEN STANDARD — Durum Kaydı

**Güncelleme:** 2026-12-10 | **Sürüm:** 0.1.0-mvp-draft
**Depo:** beenmemed-design/MO-CHEN-STANDARD
**PR:** #1 — açık ve taslak; merge edilmedi.
**Dal:** codex/bootstrap-moch-en-mvp-20261208
**Base SHA:** 0bd4dcba7643980f43a287a5a26430a1eaad3c42

## PATRON kararları
- **4-A:** PR #1 için tek seferlik kuruluş denetimi istisnası onaylandı. Yalnız bu PR'a uygulanır; Base SHA'da bulunmayan kural geriye dönük varmış gibi gösterilemez. Ayrıntı: `decisions/ADR-0002-bootstrap-exception-and-protected-paths.md`.
- **5-A:** Korumalı dosya alanları belirlendi; değişiklikler PATRON ön onayı, Base SHA diff incelemesi, CI kanıtı ve PATRON merge kararı gerektirir.

## Amaç ve bağımsızlık
- Standart belirli bir tüketici projeye, depoya, ürüne veya teknoloji yığınına bağlı değildir.
- Pilot hedeflerini PATRON seçer. Pilot 1 ve Pilot 2 farklı teknoloji yığınlarında olmalıdır; kaynak kodu ve projeye özgü kurallar CORE'a taşınmaz.
- Tarihsel örnekler ve danışmanlık çıktıları normatif standart veya çalışma zamanı bağımlılığı değildir.

## GitHub koruması
- Ruleset: `protect-main` (ID `29131508`), `active`; hedef varsayılan dal `main`.
- Bypass listesi boş; mevcut kullanıcı için bypass `never`.
- PR zorunlu; `quality-gate` ve güncel dal şartı zorunlu.
- Dal silme ve force-push engelli; izin verilen tek merge yöntemi `squash`.
- Ayarlar GitHub Ruleset API yanıtıyla 2026-12-09 tarihinde doğrulandı.

## Bağımlılık ve Python uyumluluğu
- `contracts/requirements.in` sürümlenmiş kaynak gereksinim girdisidir; `contracts/requirements.txt` CI hedefi için SHA-256 hash kilididir.
- CI kurulumları `--require-hashes` kullanır; `pip-audit` kalite kapısında korunur.
- Destek tabanı Python 3.11+'dır; CI uyumluluk matrisi 3.11 ve 3.14.10 sürümlerini denetler.

## Denetim durumu
- Google AI Studio Build'in 2026-12-09 tarihinde PR HEAD `5007ef3...` için sunduğu inceleme **danışmanlık/teknik gözlemdir; formal bağımsız AUDIT değildir**. Tam rapor metni bu depoda arşivlenmemiştir.
- Güncel PR HEAD için katkıda bulunmamış ayrı bir AUDITOR oturumunun delta denetimi gerekir. Denetim, PR'ın tam güncel HEAD SHA'sını hedeflemelidir.
- Her yeni commit önceki HEAD'e ait CI ve AUDIT kanıtlarını geçersiz kılar. CI başarısı formal AUDIT veya PATRON kabulü değildir.

## Pilot 1 öncesi mimari zorunluluk
- **F-06:** Güvenilir CI/quality-gate kaynağı, PR'ın değiştiremediği ayrı ve sabitlenmiş bir güven kaynağına taşınmalıdır. Bu iş Pilot 1 başlamadan önce tamamlanmalıdır; mevcut PR düzeltme kapsamı kalite kapısını yeniden tasarlamayı içermez.

## Kaynak kurtarma
- 2.1.1'in 18 dosyalık tam metin paketi konuşma arşivindedir; depoya aktarılmamış ve kaynak bütünlüğü doğrulanmamıştır.
- 2.1.2 için değişiklik raporu vardır; kayıpsız 18 dosyalık tam paket doğrulanmamıştır.
- v0.2 ZIP çalışma arşivindedir; GitHub'da yalnız README yönergesi bulunur.
- Bu kaynaklar tamamlanmış veya yeni MVP ile birleştirilmiş gibi gösterilmez.

## Açık işler
1. 2.1.2 tam kaynak paketini ve v0.2 ZIP içeriğini kayıpsız kurtar; envanter ve hash doğrulaması yap.
2. F-06 güvenilir CI kaynağı ayrımını Pilot 1 öncesinde tamamla.
3. Pilot 1 ve Pilot 2 teknoloji yığınlarını PATRON seçsin; adaptörleri iki gerçek tüketici projede doğrula.
4. PR #1 için bağımsız delta AUDIT'i güncel HEAD üzerinde tamamlat; nihai merge kararı PATRON'a aittir.

## Sürüm ve kanıt ilkesi
- Güncel CI sonucu PR #1'in GitHub Checks/Actions kayıtlarından tam HEAD SHA ile değerlendirilir; hareketli run numaraları bu panoda sabitlenmez.
- Gerçek pilotlar, kaynak kurtarma ve güvenlik/dağıtım gereksinimleri doğrulanmadan 1.0.0 yayımlanmaz.
- CI, şema doğrulaması veya yerel test tek başına kaynak kökenini, bağımsız denetimi, canlı sistemi ya da PATRON kabulünü kanıtlamaz.
