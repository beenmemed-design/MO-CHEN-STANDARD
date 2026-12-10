# MO CHEN STANDARD — Durum Kaydı

**Güncelleme:** 2026-12-10 | **Sürüm:** 0.1.0-mvp-draft
**Depo:** beenmemed-design/MO-CHEN-STANDARD | **PR:** #1 — açık, taslak, merge edilmedi.
**Dal:** codex/bootstrap-moch-en-mvp-20261208 | **Base:** 0bd4dcba7643980f43a287a5a26430a1eaad3c42

## PATRON kararları
- **4-A:** PR #1 için tek seferlik kuruluş denetimi istisnası; Base SHA'da bulunmayan kural geriye dönük uygulanamaz. Karar: decisions/ADR-0002-bootstrap-exception-and-protected-paths.md.
- **5-A:** Korumalı alan değişiklikleri PATRON ön onayı, Base SHA diff incelemesi, CI kanıtı ve PATRON merge kararı gerektirir.

## Amaç ve bağımsızlık
- Standart proje, ürün, depo ve teknoloji yığınından bağımsızdır; tüketici projenin kodu ve özel kuralları CORE'a taşınmaz.
- Pilot hedeflerini PATRON seçer; Pilot 1 ve Pilot 2 farklı teknoloji yığınlarında gerçek projeler olmalıdır.

## GitHub ve bağımlılık güvenliği
- protect-main Ruleset (ID 29131508) 2026-12-09 tarihinde API ile doğrulandı: active, main hedefli, bypass listesi boş.
- PR ve quality-gate zorunlu; dal güncelliği aranıyor; deletion ve force-push engelli; tek merge yöntemi squash.
- Dependabot pip izlemesi / ve /contracts; GitHub Actions izlemesi / dizinindedir.
- contracts/requirements.in sürümlü kaynak girdisidir; requirements.txt tam SHA-256 hash kilidi içerir. CI --require-hashes ve pip-audit kullanır.
- Python desteği 3.11+'dır; CI uyumluluk matrisi 3.11 ve 3.14.10 sürümlerini sınar.

## Denetim ve CI
- Google AI Studio Build'in 2026-12-09 tarihli 5007ef3 incelemesi danışmanlık/teknik gözlemdir; formal bağımsız AUDIT değildir ve tam rapor depoda arşivli değildir.
- Güncel PR HEAD, katkıda bulunmamış ayrı bir AUDITOR oturumu tarafından yeniden denetlenmelidir.
- CI başarısı formal AUDIT veya PATRON kabulü değildir. Her yeni commit önceki HEAD'in CI/AUDIT kanıtını geçersiz kılar; kanıtlar tam SHA ile eşleştirilir.

## Pilot öncesi zorunluluk ve kaynak kurtarma
- **F-06:** PR'ın değiştiremediği ayrı ve sabitlenmiş güvenilir CI/quality-gate kaynağı Pilot 1 başlamadan önce tamamlanmalıdır.
- 2.1.1'in 18 dosyalık tam paketi konuşma arşivindedir; depoya aktarılmamış ve hash doğrulaması yapılmamıştır.
- 2.1.2'nin kayıpsız 18 dosyalık paketi doğrulanmadı; v0.2 ZIP çalışma arşivindedir ve GitHub'a aktarılmadı.

## Açık işler
1. 2.1.2 ve v0.2 kaynaklarını kayıpsız kurtar; envanter/hash doğrulamasını tamamla.
2. F-06 güvenilir CI kaynağı ayrımını Pilot 1 öncesinde tamamla.
3. PATRON iki farklı teknoloji yığınındaki pilotları seçsin; adaptörleri gerçek projelerde doğrula.
4. Güncel HEAD için bağımsız delta AUDIT al; merge kararı PATRON'a aittir.

## Sürüm ilkesi
- İki gerçek pilot, kaynak kurtarma, güvenlik ve dağıtım gereksinimleri tamamlanmadan 1.0.0 yayımlanmaz.
- CI, şema doğrulaması veya yerel test tek başına kaynak kökenini, bağımsız denetimi, canlı sistemi ya da PATRON kabulünü kanıtlamaz.

## F-AUDIT-04 — Scope omission protection

- Doğrudan `required:false` düşürme yolu önceki HEAD'de engellendi.
- Yeni düzeltme, zorunlu check kimliklerini rapordan bağımsız scope manifestine bağlar; validator eksik/fazla/tekrarlı kimlikleri reddeder.
- PR #1 Base SHA'sında manifest bulunmadığından `contracts/audit-scope-manifests/pr-1-bootstrap.json` yalnız PATRON açıkça kendi SHA-256 özetini onayladıktan sonra harici güven kaynağı olabilir.
- PATRON digest onayı ve yeni HEAD için bağımsız re-AUDIT alınmadan F-AUDIT-04 kapalı sayılmaz; PR #1 merge edilmez.
