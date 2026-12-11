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
**Durum: PR #3 dokümantasyon taslağı; korumalı teknik değişiklikler PATRON ön onayı bekliyor**

PR #3'ün mevcut kapsamı yalnız dokümantasyondur. Aşağıdaki kod/workflow/adaptör görevleri, PATRON bu PR URL'sinde dosya ve kapsamı açıkça onaylamadan başlatılmayacaktır.

- [ ] PR #1'e özel canlı GitHub API smoke testini ve workflow adımını kaldır.
- [ ] GitHub API / PATRON yorum doğrulamasını `adapters/github/` altına taşı; genel sözleşme doğrulayıcısını sağlayıcıdan ayır.
- [ ] `ROADMAP.md`, güncel `STATUS.md` ve README kayıtlarını oluştur/güncelle.
- [ ] Eski PR #1 durumunu taşıyan Issue #2'yi gerçek güncel SHA ve açık işler ile güncelle.
- [ ] PR #3 için CI, artifact ve bağımsız AUDIT kanıtını tam SHA ile kaydet.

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
