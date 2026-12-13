# MO CHEN STANDARD — Yol Haritası

**Hedef:** Farklı projelerde, depolarda ve teknoloji yığınlarında yeniden kullanılabilen; PATRON kontrolünde, bağımsız denetlenebilir ve kanıta dayalı bir yazılım mühendisliği standardı oluşturmak.

Bu yol haritası tamamlanmış işleri, açık riskleri ve 1.0.0 ön koşullarını birbirinden ayırır. Yüzde ilerleme tek başına kabul kanıtı değildir.

## Aşama 0 — Bootstrap çekirdeği
**Durum: TAMAMLANDI — PR #1 birleşti**

- [x] Beş CORE belgesi ve dört rolün yetki sınırları oluşturuldu.
- [x] Test-summary ve audit-report sözleşmeleri, fixture'lar ve doğrulayıcılar eklendi.
- [x] GitHub kalite kapısı ve SHA/commit kanıt modeli kuruldu.
- [x] PR #1 bağımsız değerlendirme ve PATRON kabulünden sonra 2026-12-11 tarihinde Squash & Merge edildi.
- [x] Merge commit: `5b0a4dcd1e7034605c2990596254dec2b98c20a7`.

Bu aşama yalnızca ilk uygulanabilir çekirdek taslağını tamamlar; 1.0.0 veya üretim hazırlığını kanıtlamaz.

## Aşama 1 — Bakım ve proje hafızası
**Durum: PR #3 açık/taslak; 13 Aralık parser sertleştirme kod HEAD `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d` üzerinde CI Run `49080030210` ile 128/128 test ve 39/39 Gitleaks taraması geçti. Bu dokümantasyon senkronizasyonu sonrası güncel PR HEAD için CI, yeni PATRON ankrajı ve bağımsız delta re-AUDIT gerekir.**

PR #3, dokümantasyon güncellemeleriyle birlikte teknik bakım da içerir. Korumalı teknik yollar için PATRON ön onayı [#7626854178](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7626854178) yorumuyla, PR #3 Base SHA'sı ve dosya kapsamı belirtilerek verilmiştir. Dolayısıyla PR #3 yalnızca dokümantasyon PR'ı değildir ve teknik değişikliklerin ön onay beklediği şeklinde yorumlanmamalıdır.

- [x] PR #1'e özel canlı GitHub API smoke testini ve workflow adımını kaldır.
- [x] GitHub API / PATRON yorum doğrulamasını `adapters/github/` altına taşı; genel sözleşme doğrulayıcısını sağlayıcıdan ayır.
- [x] `ROADMAP.md`, güncel `STATUS.md` ve README kayıtlarını oluştur/güncelle.
- [x] İlk PR #3 CI kanıtını tam SHA ile kaydet: HEAD `9feb54664b2ce8c293e2bce43d661174194df0a4`, Run `48824220065`.
- [x] İlk bağımsız AUDIT'i gerçekleştir; bu tam HEAD için sonuç `KALDI` olarak raporlandı.
- [x] AUDIT'in K2 bulgusunu düzelt: Ruff ve compileall kapsamına `adapters/` dizinini ekle.
- [x] AUDIT'in belge tutarlılığı bulgusunu düzelt: CHANGELOG/ROADMAP içindeki eski kapsam ifadelerini güncelle.
- [x] Kod düzeltme HEAD `8b5a06e87830d110969c60561bd97917860ddf72` için CI/artifact kanıtını kaydet: Run `48859826093` success; 104/104 test; artifact `16562252502`, SHA-256 `9f761447711a8d9404dbb46db0d4a1fbdf21e5196a6db982aecdf9266e8a6241`.
- [x] 12 Aralık bağımsız re-AUDIT bulguları F-PR3-01/02/03/04 için düzeltmeleri uygula: HEAD-bound PATRON onayı, katı Markdown ayrıştırması, PR-only external approval, Base-SHA yol güvenliği ve regresyon testleri.
- [x] F-PR3-02 delta bulgusunu düzelt: gerçek GitHub hard-break formatı ve normal/üç boşluk girintili lazy blockquote negatif testleri; commit `01a11429353e9f2595b042e5611064c2039ceb69` ve `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3`.
- [x] Kod HEAD `ec8569dbc1ed61cee1c6034afdd0f868a75d56b3` CI/artifact kanıtı: Run `49011659262` success; 126/126 test; tested SHA `ec3bffa1260015ba74239690f5e114e91eaccdbe`; artifact `16633345230`, SHA-256 `2488dec2fb01a8660390492ab178b15ec0daf9c21bc7e2fda1b8fa0433a438ab` (ZIP içeriği açılıp digest doğrulandı).
- [x] Düzeltilmiş kod/test baseline HEAD `09d4e0857007119f3915aeb054ddc8d5d7262100` için CI/artifact kanıtını doğrula: Run `49006759774` success; 124/124; tested SHA `ebb30080e9f63ec193abebcbaf7fb7a89ea172f8`; artifact `16630138902`, SHA-256 `286878dfc6744411d1b2090c2d53e7571ae0e9c8337fc71599a486fa2017f7db` (ZIP içeriği incelendi).
- [x] İkinci denetçinin bulduğu girintili code fence parser kenar durumunu düzelt: 1–3 boşlukla açılan backtick ve tilde fence içerikleri top-level PATRON alanı sayılmaz; altı regresyon alt senaryosu eklendi.
- [x] Kod HEAD `6d6d46021eea06d3bf1b60bde936c0d6f7abac4d` CI Run `49080030210`: Python 3.11/3.14.10 ve quality-gate SUCCESS; 128/128 test; Gitleaks 39/39; artifact `16661797200` SHA-256 `e003d75a673f42a50b74ef573b0d18cc9e1403a362719a28819b28decf178736`.
- [ ] Bu doküman senkronizasyonu commit'i sonrası son PR HEAD üzerinde CI/artifact doğrulamasını tamamla; ardından yeni PATRON HEAD ankrajı al, ayrı/katkısız oturumda bağımsız delta re-AUDIT yaptır ve sonucu PATRON kabuline sun.
- [ ] Eski PR #1 durumunu taşıyan Issue #2'yi gerçek güncel SHA, re-AUDIT bulguları ve açık işler ile güncelle.

## Aşama 2 — Kaynak kökeni ve arşiv kurtarma
**Durum: Kaynak girdisi bekliyor**

- [ ] 2.1.1 kaynak paketinin mevcut 18 dosyasını gerçek kaynaktan al; dosya adlarını, boyutlarını ve SHA-256 değerlerini envantere yaz.
- [ ] 2.1.2 kayıpsız 18 dosyalık paketi gerçek kaynaktan al; kaynak sürümü/konumu ve SHA-256 envanterini kaydet.
- [ ] v0.2 ZIP dosyasını gerçek kaynaktan al; arşiv bütünlüğünü doğrula, açılmış dosya envanterini ZIP içeriğiyle karşılaştır.
- [ ] Kaynakların birbirinden farkını belgeleyip hangisinin tarihsel referans, hangisinin güncel kural kaynağı olduğunu açıkça işaretle.
- [ ] İçerik bulunamazsa eksikliği görünür tut; placeholder dosyalarını gerçek kaynak gibi sunma.

**Kabul:** Her arşiv için kaynak provenance, eksiksiz dosya listesi, SHA-256 manifesti ve bağımsız bütünlük kontrolü.

## Aşama 3 — Güven sınırı ve tedarik zinciri
**Durum: Pilot 1 öncesi zorunlu**

- [ ] **F-06:** PR tarafından değiştirilemeyen güvenilir CI/quality-gate kaynağını seç ve sabitle.
- [ ] Güvenilir politika kaynağının Base SHA / sürüm / digest ilişkisini doğrula; PR kendi değerlendirme kuralını gevşetememeli.
- [ ] Fork/PR güvenlik modeli, GITHUB_TOKEN izinleri, üçüncü taraf Actions ve secret exposure sınırlarını adversarial test et.
- [ ] **F-AUDIT-03:** pip-audit Action'ın iç runtime paketlerini de sabitleyen veya denetlenebilir, hash doğrulamalı bağımlılık kurulumunu sağlayan yaklaşımı seç ve kanıtla.
- [ ] Bağımlılık güncelleme, Action SHA yükseltme ve güvenlik advisory yanıtı için tekrarlanabilir prosedür tanımla.

**Kabul:** Değiştirilmiş PR workflow'u kendi kalite kapısının güvenilir kaynağı olarak kabul edilmemeli; güvenlik/bağımlılık kontrolleri bilinmeyen veya atlanan sonucu başarılı saymamalı.

## Aşama 4 — Pilot 1
**Durum: PATRON proje seçimi bekleniyor**

- [ ] PATRON gerçek tüketici projeyi ve düşük riskli ilk iş akışını seçer.
- [ ] Kurulum, rol ayrımı, PLAN → DEV → CI → bağımsız AUDIT → PATRON kabul → merge akışı gerçek depoda uygulanır.
- [ ] Gerçek test/CI/denetim kanıtı ve SHA ilişkileri kaydedilir.
- [ ] Güncelleme ve geri alma provası yapılır.
- [ ] Pilot retrospektifi: kaçan hata, doküman yükü, CI süresi, insan karar yükü ve bakım maliyeti.

**Kabul:** En az bir gerçek negatif senaryo yakalanır; rol sınırları korunur; pilot sonucu yalnız PATRON kabulünden sonra tamamlanır.

## Aşama 5 — Pilot 2
**Durum: PATRON proje seçimi bekleniyor**

- [ ] PATRON ikinci gerçek tüketici projeyi seçer.
- [ ] İkinci proje Pilot 1'den farklı teknoloji yığınında olur; belirli dil/framework önceden zorunlu değildir.
- [ ] Aynı CORE farklı adaptörle uygulanır; proje özel kurallar CORE'a taşınmaz.
- [ ] Kurulum, CI, audit, güncelleme ve rollback tekrar doğrulanır.
- [ ] İkinci pilot retrospektifi ve iki pilotun karşılaştırması yayımlanır.

**Kabul:** CORE/adapter sınırı gerçek iki farklı stack üzerinde kanıtlanır; ilk pilota ait gizli varsayımlar ikinci pilota sızmaz.

## Aşama 6 — 1.0.0 sürüm kabulü
**Durum: Henüz uygun değil**

- [ ] İki pilotun PATRON kabul kayıtları tamam.
- [ ] Kaynak arşivleri kurtarıldı veya kapsam dışı bırakılmaları gerekçeli ve açık şekilde karara bağlandı.
- [ ] F-06 kapatıldı; güvenilir kalite kapısı dışarıdan doğrulandı.
- [ ] F-AUDIT-03 ve tüm kritik/yüksek güvenlik bulguları kapatıldı veya açık PATRON risk kabulüyle yönetildi.
- [ ] Tüketici depolara kurulum, sürüm pinleme, update, rollback ve SHA-256 envanteri dokümante edildi ve denendi.
- [ ] Desteklenen platformlar, minimum gereksinimler, lisans ve bakım politikası tanımlandı.
- [ ] Tam CI + bağımsız release AUDIT + PATRON release kabulü kaydedildi.
- [ ] Sürüm/tag/release yalnız PATRON'un açık kararıyla yayımlandı.

**1.0.0 kuralı:** Bu maddeler kanıtlanmadan sürüm yayımlanmaz ve “production-ready” iddiası yapılmaz.

## Değişmez kararlar
- AQC veya başka bir tüketici projenin özel kalıntısı CORE'a alınmaz.
- Bir oturum tek rol taşır; DEV kendi değişikliğini denetlemez.
- AUDITOR salt okunur kalır ve Base SHA'daki kuralları esas alır.
- CI başarısı bağımsız AUDIT, PATRON kabulü, merge veya canlı doğrulama değildir.
- Bilinmeyen değer sıfır sayılmaz; doğrulanmayan iş tamamlanmış gösterilmez.
- PATRON doğal dil kullanır; nihai kabul, merge, release ve deploy yetkisi insandadır.
