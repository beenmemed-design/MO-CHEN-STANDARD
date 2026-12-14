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
**Durum: PR #3 BİRLEŞTİ — 2026-12-14, merge commit `5b3676c5883f626cc30ef2b6061d043bf5fe3320`.** Post-merge CI Run [49371279228](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49371279228) SUCCESS'tir. Aşağıdaki maddeler PR #3'ün tarihsel kapsamını ve merge sonrası kalan bağımsız işleri ayırır.

PR #3 teknik bakım ve dokümantasyon içerir. Korumalı teknik yollar için PATRON ön onayı [#7626854178](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7626854178) yorumuyla, PR #3 Base SHA'sı ve dosya kapsamı belirtilerek verilmiştir.

- [x] PR #1'e özel canlı GitHub API smoke testini/workflow adımını kaldır; adapter transport testlerini kullan.
- [x] GitHub API / PATRON yorum doğrulamasını `adapters/github/` altına taşı; genel sözleşme doğrulayıcısını sağlayıcıdan ayır.
- [x] PATRON parser'ını hard-break, lazy blockquote, girintili blockquote ve girintili backtick/tilde code fence regresyonlarıyla sertleştir.
- [x] Son doğrulanan code/test HEAD `a404c1ffd415be8c79b48f500406e00d203d35d0` için Run [49080252511](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49080252511): 128/128, Gitleaks 40/40, 10/10 required check.
- [x] Dokümantasyon senkronizasyonu commit'i `8e6ec82269b9e2c5d3e30e244bd2b1cf342cae65` için Run [49113578134](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49113578134): 128/128, Gitleaks 41/41, 10/10 required check; Python 3.11, 3.14.10 ve quality-gate SUCCESS.
- [x] Run 49113578134 artifact `16675194759`, ZIP SHA-256 `5c89299b80eda844e47db113d6abe43a36c4e8385232d3e10eb660d85f50a32a`; indirildi, hash metadata ile eşleşti ve iki JSON dosyası incelendi.
- [x] Issue #2 ve PR açıklamasını CI/kanıt/ankraj/audit durumuyla senkronize et.
- [ ] Yeni canlı PR HEAD için PATRON audit-scope ankrajı al; mevcut #7668243006 yalnızca HEAD `a404c1f...` için geçerlidir.
- [ ] DEV katkısı olmayan ve platform tarafından ayrılığı kanıtlanabilen oturumda 16 zorunlu kontrolü kapsayan bağımsız delta re-AUDIT yap.
- [ ] **F-PR3-11** dokümantasyon tutarlılığı düzeltmesini yeni HEAD üzerinde bağımsız doğrulat.
- [ ] Auditor independence provenance kanıtlanamazsa unknown bırak; model adı veya öz-beyanla GEÇTİ sayma.

**Açık riskler:** F-06 HIGH (Pilot 1 ön koşulu) ve F-AUDIT-03 MEDIUM açık. F-PR3-11 ve auditor independence teyit bekler. 1.0.0 için kaynak kurtarma, iki farklı stack pilotu ve release/operations kanıtı gereklidir. PR #3 merge edilmiştir; bu tarihsel kayıt yeni değişiklikler için merge/release/deploy izni değildir.

**Durum kaydı ilkesi:** Markdown dosyaları tarihli kanıt snapshot'larıdır. Her doküman commit'inin kendi CI sonucunu aynı commit'e yazmak yeni bir commit ve yeni CI döngüsü üretir. Bu nedenle canlı HEAD ve son check durumu GitHub PR/Actions üzerinden okunur; bu dosyalar doğrulanmış kanıt geçmişini kaydeder.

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
