# MO CHEN STANDARD — Durum Kaydı

**Güncelleme:** 2026-12-11 | **Sürüm:** 0.1.0-mvp-draft  
**Depo:** beenmemed-design/MO-CHEN-STANDARD | **Durum:** PR #1 birleşti; PR #3 düzeltmeleri uygulandı; kod düzeltmesi CI başarılı; güncel HEAD bağımsız re-AUDIT bekleniyor  
**PR #1 merge commit:** `5b0a4dcd1e7034605c2990596254dec2b98c20a7`  
**PR #1 Base:** `0bd4dcba7643980f43a287a5a26430a1eaad3c42`  
**PR #1 HEAD:** `307e49b96377a4b1a97b926b215c4d176a8f0145`

## Son doğrulanan PR #1 kanıtı
- PR #1, 2026-12-11 tarihinde PATRON tarafından Squash & Merge ile `main` dalına alındı.
- Güncel PR HEAD için CI Run [48801983437](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/48801983437) tamamlandı ve başarılı oldu.
- Python 3.11 ve 3.14.10 uyumluluk işleri başarılı; her iki matriste 100/100 test geçti, başarısız/atlanan test yok.
- PR #1 için PATRON'un onayladığı bootstrap scope manifesti: `contracts/audit-scope-manifests/pr-1-bootstrap.json`; SHA-256 `82e241aa4300d66e4d00fadef60e86ff6b577d2707ac000c8fba59d9198c68e3`. Bu onay manifest kapsamı/digest ankrajıdır; genel veya sonraki PR'lar için otomatik onay değildir.
- PR #1'e özel canlı GitHub API smoke testi PR #3 bakımında kaldırıldı; onun yerine adapter taşıma testleri kullanılıyor.

## PATRON kararları
- **4-A:** Yalnız PR #1 için tek seferlik kuruluş denetimi istisnası; Base SHA'da bulunmayan kural geriye dönük uygulanamaz. Karar: `decisions/ADR-0002-bootstrap-exception-and-protected-paths.md`.
- **5-A:** Korumalı alan değişiklikleri PATRON ön onayı, Base SHA diff incelemesi, CI kanıtı ve PATRON merge kararı gerektirir.

## Amaç ve bağlayıcı ilkeler
- Standart proje, ürün, depo ve teknoloji yığınından bağımsızdır; tüketici projenin kodu ve özel kuralları CORE'a taşınmaz.
- CORE yalnız beş bağlayıcı belge içerir: ANAYASA, PLANCI, DEV, AUDITOR, RELEASE-OPERATIONS.
- PATRON doğal dil kullanır; DEV merge/release/deploy yapmaz; DEV kendi katkısını bağımsız denetleyemez.
- CI, bağımsız AUDIT, PATRON kabulü, merge, release ve canlı doğrulama ayrı kanıtlardır.
- İki gerçek tüketici projede farklı teknoloji yığınlarıyla pilot tamamlanmadan 1.0.0 veya üretime hazır iddiası yapılmaz.

## GitHub yönetişimi
- `protect-main` Ruleset (ID `29131508`) aktif; varsayılan dalı hedefliyor, bypass listesi boş.
- PR zorunlu, `quality-gate` zorunlu ve strict, force-push/branch deletion engelli, yalnız Squash Merge açık.
- GitHub Ruleset'in zorunlu review sayısı şu anda **0**; bu ayar bağımsız denetimi otomatik olarak zorunlu kılmaz. PATRON ve AUDITOR süreç gereği ayrı kalır.
- Public görünürlük dış AI araçlarına write/admin yetkisi vermez.

## Açık teknik işler
- **F-06 — YÜKSEK / Pilot 1 ön koşulu:** PR tarafından değiştirilemeyen, ayrı ve sabitlenmiş güvenilir CI/quality-gate kaynağı tasarlanıp doğrulanmalı.
- **F-AUDIT-03 — ORTA:** `pypa/gh-action-pip-audit` Action'ının kendi iç runtime bağımlılıkları, proje `contracts/requirements.txt` hash kilidiyle kapsanmıyor. Action SHA pin'i tek başına bu iç paket kurulumunu hash-kilitlemez. Çözüm ve kanıt 1.0.0 güvenlik kabulüne eklenmeli.
- **Kaynak kurtarma:** Depoda `source-2.1.2/README.md` ve `draft-v0.2/README.md` yalnız açıklama/yer tutucu olarak mevcut; 2.1.1 tam kaynak paketi, 2.1.2'nin kayıpsız 18 dosyası ve v0.2 ZIP içeriği depoya aktarılmış ve hash doğrulanmış değildir. Kaynak sağlanmadan arşiv tamamlanmış sayılamaz.
- **İki pilot:** Hedefleri PATRON seçecek; Pilot 2, Pilot 1'den farklı teknoloji yığınında olacak.
- **Dağıtım/işletim:** Tüketici repo kurulum, sürüm sabitleme, güncelleme, geri alma, SHA-256 envanteri ve canlı doğrulama akışları pilotlarda kanıtlanmalı.

## PR #3 — Teknik bakım ve bağımsız AUDIT
- PATRON'un teknik kapsam ön onayı [#7626854178](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7626854178), Base SHA `5b0a4dcd1e7034605c2990596254dec2b98c20a7` üzerinde belirtilen korumalı tools/tests/workflow/GitHub adapter yollarını kapsıyor.
- PATRON'un PR #3 harici audit scope manifest digest onayı [#7627216004](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7627216004) ile verildi. Manifest SHA-256: `1fa79cff7b9e5540c8d0f7824a4d3b7c13b314de180e03f3dd024648d2b715af`.
- GitHub API tabanlı PATRON onayı doğrulaması `adapters/github/patron_approval.py` dosyasına taşındı; genel validator bu adapter'ı çağırıyor.
- PR #1'e özel `verify_pr1_patron_manifest_cli.py` ve workflow step'i kaldırıldı; workflow'dan artık gerekmeyen `issues: read` izni çıkarıldı.
- İlk bağımsız AUDIT, HEAD `9feb54664b2ce8c293e2bce43d661174194df0a4` üzerinde **KALDI** kararı verdi. K2 lint/compile kapsamı `adapters/` dizinini dışarıda bırakıyordu; CHANGELOG/ROADMAP içindeki iki ifade de mevcut teknik kapsamla çelişiyordu.
- Düzeltme commit'i `8b5a06e87830d110969c60561bd97917860ddf72`, Ruff ve compileall kapsamına `adapters/` dizinini ekledi ve belge tutarsızlıklarını giderdi.
- Bu kod düzeltme commit'i için CI Run [48859826093](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/48859826093) başarılı oldu: Python 3.11, Python 3.14.10 ve quality-gate job'larının tamamı başarılı; 104/104 test geçti, başarısız/atlanan test yok.
- CI artifact `16562252502` (`mo-chen-test-summary`) SHA-256: `9f761447711a8d9404dbb46db0d4a1fbdf21e5196a6db982aecdf9266e8a6241`. Artifact içindeki `test-summary.json` ve `unit-test-results.json` sayaçları eşleşiyor.
- Bu CI kanıtı yalnız kod düzeltme HEAD'i içindir. Bundan sonraki doküman güncellemesi yeni HEAD oluşturur; son HEAD için CI ve bağımsız re-AUDIT ayrıca doğrulanmalıdır.

## F-AUDIT-04 — PR #1 scope omission
PR #1 kapsamında zorunlu denetim check kimliklerinin rapordan bağımsız scope manifestine bağlanması, manifest digest'inin PATRON yorumu üzerinden doğrulanması ve canonical manifest yolunun sınırlandırılması uygulandı. PR #1'in PATRON tarafından birleştirilmesi bu bootstrap kapsamının kabul edildiğini kaydeder. Bu PR #1 manifesti sonraki PR'lar için geçerli bir audit kapsamı veya onay değildir.

## Devam sırası
1. PR #3 düzeltme HEAD'i için CI, artifact ve test kanıtını kaydet; katkı vermemiş bağımsız oturumda re-AUDIT yaptır.
2. Re-AUDIT sonucu ve kanıtları PATRON'a sun; nihai kabul/merge kararı PATRON'a aittir.
3. Kaynak arşivlerini gerçek girdilerden kurtar; dosya envanteri ve SHA-256 üret.
4. F-06 güven sınırını Pilot 1 öncesinde çöz; F-AUDIT-03 için sabitlenmiş ve doğrulanabilir tedarik zinciri kanıtı oluştur.
5. PATRON'un belirlediği iki farklı teknoloji yığınındaki gerçek pilotu tamamla.
6. Kurulum/güncelleme/rollback, güvenlik, dokümantasyon ve işletim kabul kriterleri geçmeden 1.0.0 yayımlama.

**Son durum:** PR #1 birleşti; bu depo hâlâ taslak standarttır. 1.0.0, canlı sistem veya genel üretim hazırlığı iddiası yoktur.
