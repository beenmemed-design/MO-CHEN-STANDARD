# Değişiklik Kaydı

## 0.1.0-mvp-draft — 2026-12-14 (PR #3 merge sonrası kayıt düzeltmesi)

- PATRON, PR #3'ü 2026-12-14 tarihinde Squash & Merge ile `main` dalına aldı.
- Merge commit: `5b3676c5883f626cc30ef2b6061d043bf5fe3320`.
- Post-merge CI Run [49371279228](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49371279228) SUCCESS: Python 3.11, Python 3.14.10 ve quality-gate başarılı.
- Önceki 2026-12-13 kayıtları PR #3 merge edilmeden önceki tarihsel snapshot'lardır; o bölümlerdeki "açık/taslak" ifadeleri o tarihteki durumu anlatır, güncel durumu değil.


## 0.1.0-mvp-draft — 2026-12-13 (PR #3 dokümantasyon snapshot CI sonucu)

- Dokümantasyon senkronizasyonu commit'i `8e6ec82269b9e2c5d3e30e244bd2b1cf342cae65` için CI Run [49113578134](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49113578134) **SUCCESS** oldu.
- Python 3.11 ve 3.14.10 matrix job'ları ve quality-gate başarılı; 128/128 test geçti; failed/skipped/flaky/interrupted/didNotRun/retry/expected failure sıfır; 10/10 required check başarılı.
- Tested SHA `5bff69b112312799482943f4bb09c0d56f465f5f`; ebeveynleri tam Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ve hedef HEAD `8e6ec82269b9e2c5d3e30e244bd2b1cf342cae65`.
- Gitleaks 8.30.1, Base..HEAD aralığında 41/41 non-merge commit taradı; `no leaks found`.
- pip-audit `No known vulnerabilities found` raporladı; Action kendi runtime bağımlılıklarını ayrı ve hash-lock dışı kurduğu için F-AUDIT-03 açık kaldı.
- Artifact `mo-chen-test-summary`, ID `16675194759`, 1022 bayt; ZIP SHA-256 `5c89299b80eda844e47db113d6abe43a36c4e8385232d3e10eb660d85f50a32a`. ZIP indirildi; hash metadata ile eşleşti; `test-summary.json` ve `unit-test-results.json` içerikleri doğrulandı. Sayaçlar 128/128 ve 10/10 success ile eşleşti.
- Bu CI, `8e6ec82269b9e2c5d3e30e244bd2b1cf342cae65` HEAD'ini doğrular; sonraki commit'ler için otomatik kanıt değildir. PR'ın canlı HEAD/check durumunu PR #3 ve GitHub Actions üzerinden takip et.
- Önceki PATRON onay ankrajı #7668243006 yalnız HEAD `a404c1f...` için geçerlidir; yeni HEAD için yeni PATRON ankrajı gerekir.
- R3 raporunun önceki HEAD sonucu 14 GEÇTİ / 0 KALDI / 2 DOĞRULANAMADI (DOĞRULANAMADI) idi. F-PR3-08 ve F-PR3-10 kanıtla kapandı; F-PR3-11 yeni HEAD üzerinde bağımsız teyit bekler. Auditor independence provenance unknown kalabilir.
- PR #3 açık/taslak ve merge edilmemiştir. F-06 HIGH ile F-AUDIT-03 MEDIUM açıktır; merge/release/deploy izni yoktur.


## 0.1.0-mvp-draft — 2026-12-13 (PR #3 durum ve kanıt senkronizasyonu)

- PR #3'ün son doğrulanmış kod/test baseline HEAD'i `a404c1ffd415be8c79b48f500406e00d203d35d0`, Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` olarak kaydedildi.
- CI Run [49080252511](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49080252511) SUCCESS: Python 3.11, Python 3.14.10 ve quality-gate; 128/128 test; 10/10 required check.
- Tested SHA `16bd2bbec57600b9c496c5bd7db780672b1237af`; ebeveynleri tam Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ve hedef HEAD `a404c1ffd415be8c79b48f500406e00d203d35d0`.
- Gitleaks 8.30.1, Base..HEAD aralığında 40/40 non-merge commit taradı; `no leaks found`. pip-audit temiz sonucu F-AUDIT-03 runtime hash/doğrulanabilirlik riskini kapatmaz.
- Artifact `mo-chen-test-summary`, ID `16661549763`, 1022 bayt; SHA-256 `1cc6bb4e1a34181d18b8d995c6adcc117cb973564351c45b90e97b6074ed6fdb`. ZIP ve iç JSON sayaçları doğrulandı.
- PATRON OWNER ankrajı [yorum #7668243006](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7668243006) Base/Target HEAD ve manifest SHA-256 `1fa79cff7b9e5540c8d0f7824a4d3b7c13b314de180e03f3dd024648d2b715af` ile doğrulandı; bu ankraj yalnızca `a404c1ffd415be8c79b48f500406e00d203d35d0` için geçerlidir.
- R3 audit raporu 14 GEÇTİ / 0 KALDI / 2 DOĞRULANAMADI ile **DOĞRULANAMADI** sonucundadır. F-PR3-08 artifact/log erişim bulgusu ham kanıtlar incelendikten sonra kapatıldı; F-PR3-10 PATRON ankrajı doğrulandıktan sonra kapatıldı.
- F-PR3-11 dokümantasyon tutarlılığı düzeltmesi bu dokümantasyon senkronizasyonunda sunuluyor; yeni HEAD üzerinde bağımsız doğrulamadan önce kapatılmış sayılmaz. Denetçi oturum bağımsızlığı/provenance kanıtı yoksa unknown kalır.
- Issue #2 güncel CI, artifact, PATRON ankrajı, R3 durumu, açık riskler ve sonraki adımlarla güncellendi.
- Bu doküman commit'i yeni PR HEAD oluşturur. Run 49080252511 yalnızca kod HEAD `a404c1ffd415be8c79b48f500406e00d203d35d0` için geçerlidir; bu commit'i doğrulamaz. Yeni HEAD kendi CI'sini, PATRON ankrajını ve bağımsız re-AUDIT'i bekler.
- PR #3 açık/taslak kalır. F-06 HIGH ve F-AUDIT-03 MEDIUM açıktır; merge/release/deploy izni verilmemiştir.


## 0.1.0-mvp-draft — 2026-12-13 (PR #3 girintili code fence sertleştirmesi)

- PATRON yorum parser'ı, CommonMark code fence açılışlarını 1–3 boşlukla girintili olduklarında da tanıyacak şekilde düzeltildi; açılış algılaması girintili satırları atlama işleminden önce yapılır.
- Backtick ve tilde fence'leri için ayrı regresyon testleri eklendi; her test 1, 2 ve 3 boşluk girintisini doğrular (toplam altı negatif alt senaryo).
- Kod HEAD `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d`, CI Run [49080030210](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49080030210) SUCCESS: Python 3.11, Python 3.14.10, quality-gate; **128/128** test; 0 fail/skip/flaky/interrupted/didNotRun/retry/expected failure; 10/10 required check.
- Gitleaks 8.30.1 aynı Base..HEAD aralığında **39/39** non-merge commit taradı, `no leaks found`; pip-audit `No known vulnerabilities found` raporladı.
- Tested SHA `c0b75b67a35a81e742d4350e169712d0f627ef1f`; ebeveynleri tam Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ve kod HEAD `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d` (GitHub commit API ile doğrulandı).
- Artifact ID `16661797200`, 1021 bayt; ZIP SHA-256 `e003d75a673f42a50b74ef573b0d18cc9e1403a362719a28819b28decf178736`; ZIP indirildi, hash doğrulandı ve iki JSON içeriği açılıp sayaçları kontrol edildi.
- Bu kayıt kod düzeltmesi HEAD'inin kanıtıdır. Takip eden dokümantasyon senkronizasyonu yeni HEAD oluşturur ve kendi PR CI'sinden geçmelidir. Yeni PATRON ankrajı ve bağımsız delta re-AUDIT beklenir; merge/release/deploy izni değildir.
- F-06 HIGH ve F-AUDIT-03 MEDIUM açık kalır; pip-audit'in temiz sonucu Action runtime paketlerinin hash kilidini çözmez.


## 0.1.0-mvp-draft — 2026-12-12 (PR #3 F-PR3-02 delta düzeltmesi)

- F-PR3-02 takip düzeltmesi: GitHub yorumlarındaki hard-line-break amaçlı sondaki boşluk/tab karakterleri ayrıştırma öncesi normalleştirilir; CommonMark/GFM blockquote satırları ve lazy continuation satırları boş satıra kadar top-level onay alanı sayılmaz.
- Gerçek PATRON yorum formatını (Depo ve PR alanlarında iki sondaki boşluk) kullanan pozitif regresyon testi eklendi; blockquote içinde sahte karar/HEAD alanları ve 1–3 boşlukla girintili blockquote için negatif testler eklendi.
- Kod HEAD `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3`, CI Run [49011659262](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49011659262) SUCCESS: Python 3.11, Python 3.14.10 ve quality-gate başarılı; **126/126** test, **10/10** zorunlu check.
- Tested SHA `ec3bffa1260015ba74239690f5e114e91eaccdbe`; ebeveynleri Base `5b0a4dcd1e7034605c2990596254dec2b98c20a7` ve HEAD `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3`.
- Artifact ID `16633345230`, 1019 byte; ZIP SHA-256 `2488dec2fb01a8660390492ab178b15ec0daf9c21bc7e2fda1b8fa0433a438ab`. ZIP indirildi, digest metadata ile eşleşti ve iki JSON dosyası incelendi.
- Bu CI yalnız kod/test HEAD `ec8569...` için geçerlidir; aşağıdaki dokümantasyon commit'i yeni bir HEAD oluşturur ve kendi CI'siyle doğrulanmalıdır. Yeni PATRON ankrajı ve bağımsız delta re-AUDIT beklenir; merge/release/deploy izni değildir.

- F-PR3-01: Harici PR scope onayı yorumdaki hedef HEAD, rapor \x60commits.headSha/targetSha\x60 ve GitHub API canlı PR \x60head.sha\x60 ile birebir bağlanır.
- F-PR3-02: PATRON karar/alan ayrıştırması üst seviye Markdown ile sınırlandı; fenced/indented code, blockquote, HTML comment, yinelenen alanlar ve PR dışı/null PR/Base manifestleri reddedilir.
- F-PR3-04: Base-SHA manifest yoluna kanonik POSIX ve traversal koruması eklendi; Base SHA eşlemesi, harici argüman reddi ve CLI regresyon testleri eklendi.
- F-PR3-03 kanıt güncellemesi: düzeltilmiş kod/test baseline HEAD \x6009d4e0857007119f3915aeb054ddc8d5d7262100\x60, CI Run [49006759774](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49006759774) SUCCESS, **124/124** test, **10/10** zorunlu check ve artifact ID \x6016630138902\x60 (SHA-256 \x60286878dfc6744411d1b2090c2d53e7571ae0e9c8337fc71599a486fa2017f7db\x60). Artifact ZIP içeriği bağımsız olarak açılıp kontrol edildi.
- CI tested SHA \x60ebb30080e9f63ec193abebcbaf7fb7a89ea172f8\x60; parent'ları tam Base \x605b0a4dcd1e7034605c2990596254dec2b98c20a7\x60 ve HEAD \x6009d4e0857007119f3915aeb054ddc8d5d7262100\x60.
- Dokümantasyon senkronizasyonu ayrı bir takip commit'idir; Run 49006759774 bu sonraki doküman commit'ini test etmiş sayılmaz. Son HEAD kendi CI'si ve bağımsız delta re-AUDIT ile doğrulanmalıdır.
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
