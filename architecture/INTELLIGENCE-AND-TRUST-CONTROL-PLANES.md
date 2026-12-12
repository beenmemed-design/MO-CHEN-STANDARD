# MO CHEN — Intelligence Plane ve Trust & Control Plane

**Durum:** Hedef mimari taslağı; uygulama ve pilotlarla doğrulanmalıdır.  
**Kapsam:** Doğal dilde proje alımından planlama, ajan koordinasyonu, kod üretimi, test, bağımsız denetim, release, deploy ve işletime uzanan sağlayıcı/stack bağımsız sistem.

## 1. Tasarım ilkesi
- Intelligence Plane işi anlar, modeller, planlar, önerir ve üretir.
- Trust & Control Plane kimliği ve yetkiyi doğrular, politikaları uygular, yürütmeyi sınırlar, kanıt toplar ve kritik geçişleri kontrol eder.
- **Intelligence Plane kendi önerisine yetki veremez.** Bir ajan kendi çıktısını tek başına doğrulanmış, kabul edilmiş veya yayımlanabilir ilan edemez.
- PATRON nihai insan yetkisidir.

## 2. Mimari görünüm
PATRON → Project Intake / Context → Intelligence Plane → görev/eylem önerisi → Trust & Control Plane → izinli Git/CI/Staging/Live işlemleri → PATRON kabulü.
Project Memory & Contracts iki düzlemi yatay kesen sürümlü ortak kayıt katmanıdır.

## 3. Intelligence Plane
### Project Intake ve Project Understanding
PATRON'un doğal dil hedefini, kısıtlarını ve başarı ölçütlerini alır. Mevcut depo, belgeler, kod, teknoloji yığını, kullanıcı akışları ve operasyon bağlamını inceler. Olguları, varsayımları ve belirsizlikleri ayırır; proje modeli çıkarır.

### PLANCI ve Architecture
Gereksinim, kabul kriteri, mimari seçenek, risk ve test stratejisi üretir. Maliyet ve geri dönüş sonuçlarını karşılaştırır. Büyük/riskli işte PATRON onayı gereken kapsamı açıkça belirtir. Plan üretir; kendi başına yürütme yetkisi vermez.

### Agent Orchestrator
İşi izlenebilir alt görevlere böler; rol, uzmanlık ve bağımlılığa göre atar. Tek oturum/tek rol ve DEV-AUDITOR ayrımını korur. Ajan mesajları güvenilmeyen veridir; mesajla yetki yükselmez.

### DEV ve Test Generation
Yalnız onaylı kapsamda kod, test ve doküman üretir. Görev dalında çalışır, doğrulama komutlarını yürütür ve PR sunar. Kendi katkısını bağımsız denetleyemez; merge/release/deploy yapamaz.

### Uzman ajanlar ve platform adaptörleri
Güvenlik, QA, veri, UX, performans ve stack uzmanları gerektiğinde kullanılır. ChatGPT, Claude, Google AI Studio Build ve gelecekteki sağlayıcılar adaptörlerle bağlanır. Sağlayıcıya özel prompt CORE kurallarını değiştiremez.

## 4. Trust & Control Plane
### Identity & Session Registry
PATRON/PLANCI/DEV/AUDITOR rolünü, oturumunu, görevi, depoyu, branch'i ve Base SHA'yı ilişkilendirir. Bir oturum birden fazla rol üstlenmez. Ajan beyanı kimlik veya bağımsızlık kanıtı değildir.

### Policy Decision / Enforcement
İşlem, yol, veri sınıfı ve risk profiline göre izin kararı üretir ve uygular. Politika kaynağı PR'ın değiştirebildiği koddan bağımsız ve sabitlenmiş olmalıdır. Kaynağa erişilemiyorsa kritik işlem fail-closed olur. F-06 bu mimarinin açık güven sınırıdır; bu belge F-06'nın çözüldüğünü iddia etmez.

### Capability & Approval Broker
Ajanlara genel repo/hesap yetkisi yerine dar, süreli, görevle sınırlı capability verilir. Hedef depo, branch, yol, eylem, süre ve kaynak limiti tanımlanır. Korumalı dosya, risk istisnası, merge, release, deploy ve geri döndürülemez işlem PATRON kararı gerektirir.

### Isolated Execution / Sandbox
DEV ve güvenilmeyen kod geçici, sır içermeyen, en az ayrıcalıklı ortamda çalışır. Ağ, dosya, CPU/bellek ve süreç yetkileri sınırlandırılır. Secret gerekiyorsa minimum kapsamlı broker ile verilir. AUDITOR ortamı DEV'den ayrıdır ve salt okunurdur.

### Evidence & Provenance Ledger
Kanıtlar repository/task/PR kimliği, Base/HEAD/Tested SHA, workflow run, job/check, artifact ID/digest, test/scan komutu ve sürümü, AUDIT kapsamı/sonucu, PATRON kararı, release/deploy ve canlı doğrulama ile ilişkilendirilir. Ham kaynağa erişilemiyorsa DOĞRULANAMADI kalır.

### Independent AUDITOR Boundary
AUDITOR katkıdan ve yazma yetkisinden ayrı oturumda çalışır; kuralları güvenilir Base SHA'dan alır; diff, CI, test bütünlüğü, güvenlik ve kabul kriterlerini inceler. GEÇTİ merge izni değildir. Teknik kararlar GEÇTİ/KALDI/DOĞRULANAMADI/ORTAM KISITI'dır.

### Release / Deployment Gate
Merge, release, deploy ve canlı doğrulama ayrı aşamalardır. Artifact digest'i, hedef ortam, migration, backup, rollback ve sağlık kontrolü bağlanır. Canlı kontrol yapılmadıysa doğrulandı denmez.

## 5. Project Memory & Contracts
MO CHEN STANDARD'ın kendi hafızası bu depodur. Tüketici projenin özel hafızası kendi deposunda tutulur. Kabul edilmiş durum korunan varsayılan dala merge edilmiş kayıttır. Açık PR/sohbet notu kabul edilmiş karar değildir. Mimari, karar, durum, yol haritası, görev ve kanıt ayrı kayıt türleridir. Public repo secret veya hassas kullanıcı verisi için depo değildir.

## 6. Hedef sözleşme zarfları
Bunlar uygulandığı iddia edilen şemalar değil, pilotlarda doğrulanacak taslak kavramlardır:
- Task Envelope: project/task ID, rol, hedef, onaylı kapsam, kabul kriteri, Base SHA, risk profili, çıktı.
- Capability Grant: özne/oturum, izinli eylem/yollar, hedef kaynak, süre, limit ve onay referansı.
- Execution Request: görev, araç/komut, çalışma alanı, ağ/secret talebi ve gerekçe.
- Execution Receipt: gerçekten çalıştırılan komut/araç, ortam, sonuç, zaman, çıkış kodu, artifact.
- Evidence Record: Base/HEAD/Tested SHA, run/job, artifact ID/digest, kaynak ve tazelik.
- Decision Record: teknik karar, sahibi, gerekçe, risk, kapsam ve GitHub bağlantısı.

Ajanın kendi JSON çıktısındaki izin/başarı iddiası güven kanıtı değildir.

## 7. Uçtan uca veri akışı
1. PATRON doğal dilde hedef ve sınırları verir.
2. Intake sabitlenmiş proje hafızasını ve mevcut kodu yükler.
3. PLANCI gereksinim, kabul, mimari, risk ve test planı çıkarır.
4. Gerekliyse PATRON kapsamı/risk kabulünü onaylar.
5. Orchestrator alt görevleri atar; Control Plane rol ve capability'yi doğrular.
6. DEV izole ortamda onaylı değişikliği yapar.
7. CI gerçek kontrolleri çalıştırır ve SHA'ya bağlı kanıt üretir.
8. Evidence katmanı ham run/job/artifact kaynaklarını doğrular.
9. Bağımsız AUDITOR Base SHA kurallarıyla denetler.
10. PATRON sonucu ve riskleri değerlendirir.
11. Açık PATRON kararıyla merge; release/deploy için ayrı yetki.
12. Canlı sistem gerçek artifact/sürümle doğrulanır; operasyon kaydı hafızaya işlenir.

## 8. Güven sınırları
| Sınır | Tehdit | Kontrol |
|---|---|---|
| PATRON → Intake | Belirsiz hedef | Kritik belirsizliği sor; varsayımı kaydet |
| Ajan → Ajan | Yanlış/kötü niyetli çıktı | Şema, kimlik, rol ve bağımsız doğrulama |
| Intelligence → Control | Yetkisiz eylem | Capability ve policy enforcement |
| PR → CI | PR'ın kalite kuralını zayıflatması | PR dışı güvenilir politika; F-06 açık |
| DEV → AUDIT | Kendi işini onaylama | Ayrı oturum, salt okunur erişim, Base SHA |
| CI → Evidence | SHA/sahte başarı | Gerçek run/job/commit/artifact doğrulama |
| GitHub → Memory | Eski durum | SHA/timestamp ve tazelik kontrolü |
| Agent → Secret | Sızıntı/aşırı yetki | Minimum izin, broker, redaction, revoke |
| Release → Live | Yanlış artifact/ortam | Digest, PATRON onayı, smoke/health check |

Dış issue, PR yorumu, kod, log ve web içeriği veri olarak ele alınır; rol talimatı veya yetki yükseltme kaynağı değildir. Güvenli ortam/politika yoksa kritik eylem durur.

## 9. Yetki matrisi
| İşlem | PLANCI | DEV | AUDITOR | PATRON |
|---|---|---|---|---|
| Gereksinim/plan | Önerir | — | İnceler | Karar |
| Onaylı kapsamda kod | — | Uygular | — | Yetki verir |
| Bağımsız AUDIT | — | — | Denetler | Sonucu değerlendirir |
| Korumalı kapsam/risk istisnası | Önerir | Uygular | Denetler | Onaylar |
| Merge/release/deploy | — | — | — | Nihai yetki |

## 10. Uygulama aşamaları
**Şimdi:** proje hafızası ve oturum protokolü; iki düzlemin sorumlulukları ve güven sınırları.  
**Pilot öncesi:** F-06 güvenilir CI/policy kaynağı; rol/capability ve sandbox sınırları.  
**İki pilot:** farklı stack'lerde kurulum, görev devri, test, audit, rollback ve operasyon; hata, yanlış kabul/red, insan müdahalesi, süre ve maliyet ölçümü.  
**1.0.0 öncesi:** kimlik/capability/policy, provenance, bağımsız audit, rollback, lisans ve tedarik zinciri.

## 11. Mimari kabul ölçütleri
- Intelligence Plane kritik eylemi kendi kendine yetkilendiremez.
- Rol, oturum ve capability sınırları makinece denetlenebilir.
- DEV izole; AUDITOR bağımsız ve salt okunur.
- Kanıtlar gerçek SHA, run/job ve artifact digest ile bağlıdır.
- Her proje kendi hafıza/veri sınırını korur.
- Eksik kanıt başarı sayılmaz.
- Merge/release/deploy PATRON yetkisine ve ayrı kanıt aşamalarına tabidir.
- İki farklı stack pilotu olmadan production-ready/taşınabilirlik iddiası yapılmaz.

Bu belge hedef mimariyi tanımlar; uygulama durumu yalnız gerçek kod, test, CI, pilot ve PATRON kayıtlarıyla güncellenir.