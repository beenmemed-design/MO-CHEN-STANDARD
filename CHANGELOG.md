# Değişiklik Kaydı

## 0.1.0-mvp-draft — PR #3 dokümantasyon ve teknik bakım (2026-12-11)
- PR #1, merge commit `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ile PATRON tarafından main dalına birleştirildi.
- PR #1'e özel canlı GitHub API smoke testinin ve yalnız ona ait workflow adımının kaldırılması sonraki teknik bakım kapsamına alındı; korumalı dosya değişikliği için PATRON ön onayı bekleniyor.
- GitHub API / PATRON onay doğrulamasının `adapters/github/` içine taşınması planlandı; PR #3'te henüz uygulanmadı.
- `ROADMAP.md` eklendi; kaynak kurtarma, F-06, F-AUDIT-03, iki pilot ve 1.0.0 kabul kapıları sıralandı.
- PATRON'un PR #3 üzerindeki ön onayıyla GitHub API onay doğrulaması `adapters/github/patron_approval.py` dosyasına taşındı; general validator sağlayıcı HTTP kodundan ayrıldı.
- PR #1'e özel canlı API CLI smoke dosyası/workflow step'i ve gereksiz `issues: read` izni kaldırıldı; adapter transport birim testleri eklendi.
- Yapı doğrulayıcısı ROADMAP ve yeni GitHub adapter/test dosyalarını zorunlu listeye aldı.


## 0.1.0-mvp-draft — 2026-12-10 (PR #1 bağımsız AUDIT düzeltmeleri)
- Pilot 2'nin teknoloji yığını PATRON seçimine bırakıldı ve Pilot 1'den farklı olma şartı netleştirildi.
- Dependabot pip izlemesi depo kökü `/` ve `/contracts` için ayrı girdilerle tanımlandı; GitHub Actions bağımlılık izlemesi korundu.
- `contracts/requirements.in` çapraz-platform kaynak girdisi ve geçişli sürüm pinleri eklendi; `contracts/requirements.txt` Ubuntu CI hedefi için SHA-256 wheel hash'leriyle kilitlendi. Python 3.11/3.14 CI kurulumları `--require-hashes` zorunlu kılar.
- Python 3.11+ tabanı Ruff ve CI uyumluluk matrisiyle hizalandı; `quality-gate` zorunlu check kimliği korunacak.
- PR'a özel tarihsel danışman incelemesi zorunlu dosya listesinden çıkarıldı.
- Test-summary check URL'leri için HTTPS semantik doğrulaması ve regresyon testleri eklendi.
- Smoke test numaralandırması ve GitHub/Ruleset durum kaydı güncellendi.
- F-06 kalite kapısı güven sınırı riski Pilot 1 öncesi zorunlu mimari iş olarak kaydedildi.
- `STATUS.md` sadeleştirildi; 5007ef3 incelemesi formal bağımsız AUDIT değil, danışmanlık değerlendirmesi olarak doğru sınıflandırıldı. Güncel HEAD için bağımsız delta AUDIT gerekliliği açıkça korundu.

## 0.1.0-mvp-draft — 2026-12-08
- Beş çekirdek belgeyle rol ve yaşam döngüsü tanımlandı.
- Test özeti ve denetim raporu için makine sözleşmeleri eklendi.
- Doğrulayıcılar, pozitif/negatif örnekler ve birim testleri eklendi.
- GitHub read-only minimum izinli kalite kapısı hazırlandı.
- ChatGPT ve Google AI Studio Build yönergeleri eklendi.
- PATRON'un doğal dil kullanması temel ilke yapıldı.
- 2.1.2 ve v0.2 kaynak eksikleri açıkça kaydedildi.
