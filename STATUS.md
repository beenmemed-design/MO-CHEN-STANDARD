# MO CHEN STANDARD — Durum Kaydı

**Güncelleme:** 2026-12-13 | **Sürüm:** 0.1.0-mvp-draft  
**Depo:** beenmemed-design/MO-CHEN-STANDARD | **Durum:** PR #1 birleşti; PR #3 açık/taslak. Parser'ın 1–3 boşlukla girintili backtick/tilde code fence düzeltmesi kod HEAD `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d` üzerinde CI'da 128/128 test ile doğrulandı; dokümantasyon senkronizasyonu ve yeni HEAD için son CI, PATRON ankrajı ve bağımsız re-AUDIT bekleniyor  
**PR #1 merge commit:** `5b0a4dcd1e7034605c2990596254dec2b98c20a7`  
**PR #1 Base:** `0bd4dcba7643980f43a287a5a26430a1eaad3c42`  
**PR #1 HEAD:** `307e49b96377a4b1a97b926b215c4d176a8f0145`


## Güncel PR #3 kanıt durumu — 2026-12-13

- PR #3 Base SHA: `5b0a4dcd1e7034605c2990596254dec2b98c20a7`; parser düzeltmesi kod HEAD: `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d`.
- Parser, 1–3 boşlukla girintilenmiş backtick ve tilde fence açılışlarını, içeriği top-level PATRON alanı olarak değerlendirmeden önce tanır. İki yeni test metodu altı kombinasyonu (1/2/3 boşluk × backtick/tilde) kapsar.
- CI Run [49080030210](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49080030210) — **SUCCESS**: Python 3.11, Python 3.14.10 ve quality-gate job'larının tamamı başarılı; **128/128** test, **0** fail/skip/flaky/interrupted/didNotRun/retry/expected failure; 10/10 required check success.
- Tested SHA: `c0b75b67a35a81e742d4350e169712d0f627ef1f`; GitHub commit nesnesi imza doğrulaması başarılı, ebeveynleri tam Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ve kod HEAD `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d`.
- Gitleaks 8.30.1: Base..HEAD aralığında **39/39 non-merge commit** tarandı; `no leaks found`. pip-audit: `No known vulnerabilities found`; bu sonuç F-AUDIT-03'ü kapatmaz.
- Artifact `mo-chen-test-summary`, ID `16661797200`, 1021 bayt; ZIP SHA-256 `e003d75a673f42a50b74ef573b0d18cc9e1403a362719a28819b28decf178736`. ZIP içeriği açıldı; test-summary ve unit-test JSON sayaçları eşleşti.
- Bu kanıt kod düzeltmesi HEAD `6d6d460...` içindir. Bu dokümantasyon senkronizasyonu ayrı bir commit oluşturur; o yeni PR HEAD kendi CI kontrolünden geçmeden yeni PATRON ankrajı veya bağımsız re-AUDIT başlatılmamalıdır.
- Önceki PATRON yorumu [#7659804853](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7659804853), iki adet `- SHA-256:` satırı ve parser'ın beklediği biçimle uyuşmayan HEAD etiketi içerir; yeni yorum tek manifest `- SHA-256:` alanı ve `- Target HEAD SHA:` biçimiyle hazırlanmalıdır.
- **Açık riskler:** F-06 HIGH (Pilot 1 ön koşulu) ve F-AUDIT-03 MEDIUM (Action runtime bağımlılıklarının hash kilidi) aynen açık kalır. PR #3 merge edilmemiştir; bağımsız AUDIT ve PATRON kabulü beklenir.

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

## PR #3 — Önceki doğrulama geçmişi (12 Aralık 2026 ve öncesi)

- PR #3 Base SHA: `5b0a4dcd1e7034605c2990596254dec2b98c20a7`.
- 12 Aralık 2026 bağımsız delta re-AUDIT, HEAD `7b6cc0521fe258e53537edff77f48f76a2c28f5e` üzerinde **KALDI** kararı verdi. F-PR3-01 HEAD/kimlik bağlama mantığı geçti; F-PR3-02 gerçek GitHub yorum formatındaki hard-line-break boşluklarını reddediyor ve lazy blockquote devam satırlarını top-level sayabiliyordu. F-PR3-03 önceki HEAD için geçti; F-PR3-04 geçti (AUDITOR ortamında jsonschema eksikliği not edildi).
- **F-PR3-02 kod düzeltmesi:** `adapters/github/patron_approval.py` içindeki satır normalizasyonu sondaki boşluk/tab karakterlerini kaldırır. Ayrıştırıcı hem `>` hem de üç boşlukla girintilenmiş `   >` blockquote açılışlarını izler ve boş satıra kadar lazy continuation satırlarını güvenilir alanlardan dışlar.
- **Regresyon testleri:** `tests/test_contracts.py`, gerçek PATRON yorumundaki iki-son-boşluk Markdown hard break formatıyla pozitif testi güncelledi; lazy blockquote içinde sahte karar ve hedef HEAD etiketi için negatif testleri ekledi/genişletti.
- Düzeltme commit'leri: `01a11429353e9f2595b042e5611064c2039ceb69` (hard-break/lazy quote fix) ve `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3` (1–3 boşlukla girintili blockquote regresyonu).
- **Kod düzeltmesi HEAD:** `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3`. **CI Run [49011659262](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49011659262): SUCCESS**; Python 3.11, Python 3.14.10 ve quality-gate job'larının üçü de başarıyla tamamlandı.
- **Test/artifact kanıtı:** 126 discovered / 126 passed / 0 failed / 0 skipped / 0 flaky / 0 interrupted / 0 didNotRun / 0 retry / 0 expectedFailures; 10/10 required check success. Tested SHA `ec3bffa1260015ba74239690f5e114e91eaccdbe`; tested commit ebeveynleri tam olarak Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ve HEAD `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3`. Artifact `mo-chen-test-summary`, ID `16633345230`, 1019 bytes, ZIP SHA-256 `2488dec2fb01a8660390492ab178b15ec0daf9c21bc7e2fda1b8fa0433a438ab`; ZIP indirildi, hash eşleşti, `test-summary.json` ve `unit-test-results.json` açılarak incelendi.
- Log kanıtı: iki Python matrisinde 126/126 test; Ruff, compileall, yapı ve schema/fixture kontrolleri başarılı; 4 valid / 13 invalid fixture; Gitleaks `No leaks detected`; pip-audit `No known vulnerabilities found`. Bu son ifade F-AUDIT-03'ü kapatmaz; Action iç runtime bağımlılıklarının hash kilidi ayrı açık kalır.
- Harici audit-scope manifesti bilerek repoya commit edilmez. PATRON onaylı tam girdi 856 byte ve SHA-256 `1fa79cff7b9e5540c8d0f7824a4d3b7c13b314de180e03f3dd024648d2b715af`; 16 zorunlu check ID'sini içerir. Manifest, bağımsız AUDITOR'a ayrıca sağlanmalıdır.
- PATRON'un yorum [#7657127384](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7657127384) ankrajı yalnız HEAD `7b6cc0521fe258e53537edff77f48f76a2c28f5e` içindi; yeni HEAD için geçerli değildir. Doküman senkronizasyonu tamamlandıktan ve son CI doğrulandıktan sonra yeni PATRON ankrajı gerekir.
- **Tarihsel not (12 Aralık snapshot):** O tarihte yeni bağımsız re-AUDIT bekleniyordu. 13 Aralık kod HEAD `6d6d460...` için yeni CI kanıtı yukarıdaki güncel bölümde kayıtlıdır; yeni PATRON HEAD ankrajı ve bağımsız re-AUDIT hâlâ gereklidir. CI başarısı PR kabulü veya merge izni değildir.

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
