# Değişiklik Kaydı

## 0.1.0-mvp-draft — 2026-12-12 (PR #3 bağımsız re-AUDIT düzeltmeleri)
- F-PR3-01: Harici PR scope onayı PATRON yorumundaki hedef HEAD, rapor commits.headSha/targetSha ve GitHub API canlı PR head.sha ile birebir bağlanır.
- F-PR3-02: PATRON kararı/alanları üst seviye Markdown satırlarından ayrıştırılır; fenced/indented code, blockquote ve HTML comment içeriği yok sayılır; yinelenen alanlar ve PR dışı/null PR/Base manifestler reddedilir.
- F-PR3-04: Base-SHA manifest yoluna kanonik POSIX yol ve traversal koruması eklendi; Base SHA eşlemesi, dış onay argümanı reddi ve CLI negatif regresyon testleri eklendi.
- F-PR3-03: Durum kaydı eski audit HEAD'inin CI kanıtını tarihsel olarak ayırır; yeni düzeltme HEAD'i için CI ve bağımsız delta re-AUDIT beklenmektedir.
- PR #3 açık/taslak kalır; merge ve nihai kabul kararı PATRON'a aittir.


## 0.1.0-mvp-draft — PR #3 teknik bakım ve audit düzeltmeleri (2026-12-11)
- PR #1, merge commit `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ile PATRON tarafından main dalına birleştirildi.
- PR #3'ün korumalı teknik bakım kapsamı, PATRON'un [#7626854178 numaralı ön onay yorumu](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7626854178) ile açıkça onaylandı.
- GitHub API / PATRON onay doğrulaması `adapters/github/patron_approval.py` içine taşındı; genel contract validator sağlayıcıya özgü HTTP taşıma kodundan ayrıldı.
- PR #1'e özel canlı GitHub API smoke test dosyası ve workflow adımı kaldırıldı; artık gerekmeyen `issues: read` izni çıkarıldı.
- GitHub adapter transport testleri eklendi; yapı doğrulayıcısı ROADMAP, adapter paketi, modül ve yeni testi zorunlu kontrol listesine aldı.
- İlk bağımsız PR #3 AUDIT'i, tam olarak HEAD `9feb54664b2ce8c293e2bce43d661174194df0a4` üzerinde `KALDI` sonucu verdi. Bulgular: lint/compile kapsamının `adapters/` dizinini dışarıda bırakması ve CHANGELOG/ROADMAP içindeki bayat kapsam ifadeleri.
- Düzeltme commit'i `8b5a06e87830d110969c60561bd97917860ddf72` Ruff ve compileall kapsamına `adapters/` dizinini ekledi ve belge tutarsızlıklarını giderdi. CI Run `48859826093` başarılı oldu; Python 3.11/3.14.10 ve quality-gate job'ları geçti, 104/104 test çalıştı. Artifact `16562252502`, SHA-256 `9f761447711a8d9404dbb46db0d4a1fbdf21e5196a6db982aecdf9266e8a6241`. Sonraki HEAD değişiklikleri için yeni CI ve bağımsız re-AUDIT gerekir.
- F-06 güven sınırı ve F-AUDIT-03 Action runtime bağımlılıklarının hash kilidi açık kalır; bu PR bunları kapatmaz.

## 0.1.0-mvp-draft — 2026-12-10 (PR #1 bağımsız AUDIT düzeltmeleri)
- Pilot 2'nin teknoloji yığını PATRON seçimine bırakıldı ve Pilot 1'den farklı olma şartı netleştirildi.
- Dependabot pip izlemesi depo kökü `/` ve `/contracts` için ayrı girdilerle tanımlandı; GitHub Actions bağımlılık izlemesi korundu.
- `contracts/requirements.in` çapraz-platform kaynak girdisi ve geçişli sürüm pinleri eklendi; `contracts/requirements.txt` Ubuntu CI hedefi için SHA-256 wheel hash'leriyle kilitlendi. Python 3.11/3.14 CI kurulumları `--require-hashes` zorunlu kılar.
- Python 3.11+ tabanı Ruff ve CI uyumluluk matrisiyle hizalandı; `quality-gate` zorunlu check kimliği korunacak.
- PR'a özel tarihsel danışman incelemesi zorunlu dosya listesinden çıkarıldı.
- Test-summary check URL'leri için HTTPS semantik doğrulaması ve regresyon testleri eklendi.
- Smoke test numaralandırması ve GitHub/Ruleset durum kaydı güncellendi.
- F-06 kalite kapısı güven sınırı riski Pilot 1 öncesi zorunlu mimari iş olarak kaydedildi.
- `STATUS.md` sadeleştirildi; 5007ef3 incelemesi formal bağımsız AUDIT değil, danışmanlık/teknik gözlem olarak doğru sınıflandırıldı. Güncel HEAD için bağımsız delta AUDIT gerekliliği açıkça korundu.

## 0.1.0-mvp-draft — 2026-12-08
- Beş çekirdek belgeyle rol ve yaşam döngüsü tanımlandı.
- Test özeti ve denetim raporu için makine sözleşmeleri eklendi.
- Doğrulayıcılar, pozitif/negatif örnekler ve birim testleri eklendi.
- GitHub read-only minimum izinli kalite kapısı hazırlandı.
- ChatGPT ve Google AI Studio Build yönergeleri eklendi.
- PATRON'un doğal dil kullanması temel ilke yapıldı.
- 2.1.2 ve v0.2 kaynak eksikleri açıkça kaydedildi.
