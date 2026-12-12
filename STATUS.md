# MO CHEN STANDARD — Durum Kaydı

**Güncelleme:** 2026-12-12 | **Sürüm:** 0.1.0-mvp-draft  
**Depo:** beenmemed-design/MO-CHEN-STANDARD | **Durum:** PR #1 birleşti; PR #3 açık; 12 Aralık re-AUDIT KALDI; düzeltmeler eklendi, yeni HEAD CI ve delta re-AUDIT bekliyor  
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

- PR #3 Base SHA: \x605b0a4dcd1e7034605c2990596254dec2b98c20a7\x60.
- 12 Aralık 2026 bağımsız re-AUDIT, önceki HEAD \x60e20e421589de5db91607919698cab0abe547aba8\x60 üzerinde **KALDI** kararı verdi. Bulgular: F-PR3-01 (HIGH), F-PR3-02 (MEDIUM), F-PR3-03 (MEDIUM), F-PR3-04 (MEDIUM); F-PR3-05 (LOW) geçti.
- F-PR3-01/02 düzeltmeleri: harici PATRON PR onayı yorumdaki hedef HEAD, audit raporunun \x60commits.headSha/targetSha\x60 alanları ve GitHub API canlı PR HEAD'iyle birebir eşleşir; eski HEAD onayı tekrar kullanılamaz. Karar/alan ayrıştırıcısı yalnız üst seviye Markdown alanlarını kabul eder; fenced/indented code, blockquote, HTML comment ve yinelenen alanlar onay sayılmaz.
- PR yorumuna dayalı harici onay yalnız \x60scope=pr\x60, pozitif \x60pullRequest\x60 ve geçerli/dolu \x60baseSha\x60 manifestleri için kullanılabilir. Release/snapshot/install kapsamları PR yorumuyla yetkilendirilemez.
- F-PR3-04 düzeltmeleri: Base-SHA manifest yolu kanonik repository-relative POSIX yolu olmak zorundadır; traversal, boş/geçersiz yol, geçersiz/mismatch Base SHA ve harici digest/onay argümanları reddedilir. Pozitif/negatif ve CLI regresyon testleri eklendi.
- **Düzeltilmiş kod/test baseline HEAD:** \x6009d4e0857007119f3915aeb054ddc8d5d7262100\x60.
- **CI Run [49006759774](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49006759774): GEÇTİ.** Base SHA \x605b0a4dcd1e7034605c2990596254dec2b98c20a7\x60, HEAD \x6009d4e0857007119f3915aeb054ddc8d5d7262100\x60; Python 3.11, Python 3.14.10 ve quality-gate işleri success.
- Test özeti: **124 discovered / 124 passed / 0 failed / 0 skipped / 0 flaky / 0 interrupted / 0 didNotRun / 0 retry / 0 expectedFailures**. Zorunlu check'ler: **10/10 success**. Yapı doğrulaması: **51 required files**. Contract fixture doğrulaması: **4 valid / 13 invalid fixtures**. Secret scan, Ruff, compile, dependency audit ve summary enforcement geçti.
- CI'nin tested SHA'sı \x60ebb30080e9f63ec193abebcbaf7fb7a89ea172f8\x60; tested commit parent'ları tam olarak Base \x605b0a4dcd1e7034605c2990596254dec2b98c20a7\x60 ve PR HEAD \x6009d4e0857007119f3915aeb054ddc8d5d7262100\x60 olarak raporlandı.
- **Artifact:** \x60mo-chen-test-summary\x60, ID \x6016630138902\x60, boyut 1021 byte, ZIP SHA-256 \x60286878dfc6744411d1b2090c2d53e7571ae0e9c8337fc71599a486fa2017f7db\x60. ZIP indirildi; \x60test-summary.json\x60 ve \x60unit-test-results.json\x60 açılarak test sayaçları, Base/HEAD/tested SHA ve 10 required check sonucu çapraz doğrulandı.
- Önceki audit ankrajı [PATRON yorumu #7656461671](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7656461671), yalnız eski HEAD \x60e20e421589de5db91607919698cab0abe547aba8\x60 için geçerlidir. Yeni HEAD'e taşınamaz; aynı manifest/digest için PATRON'un yeni hedef HEAD'i açıkça bağlayan yeni kapsam ankrajı gerekir.
- Bu kayıt, CI tarafından doğrulanmış kod/test baseline'ını tanımlar. Ardından yapılan dokümantasyon senkronizasyonu commit'i ayrı bir HEAD oluşturur ve kendi PR CI koşusuyla doğrulanmalıdır; run 49006759774 daha sonraki dokümantasyon commit'ini test etmiş gibi yorumlanmamalıdır.
- PR #3 açık/taslak kalır; bağımsız delta re-AUDIT ve PATRON kabulü beklenir. **Merge yapılmamalıdır.** Nihai kabul ve merge kararı PATRON'a aittir.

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
