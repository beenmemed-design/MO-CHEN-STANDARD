# MO CHEN — Intelligence Plane ve Trust & Control Plane Hedef Mimarisi

**Durum:** DRAFT — mimari tasarım ve uygulama gereksinimleri. Bu belge çalışan bir runtime bulunduğunu veya production-ready olunduğunu iddia etmez.  
**Kapsam:** Doğal dilde proje alımından proje anlama, planlama, ajan koordinasyonu, kod üretimi, test, bağımsız denetim, kontrollü teslimat ve işletime uzanan sağlayıcı ve teknoloji yığını bağımsız sistem.  
**Normatif terimler:** ZORUNLU, bağlayıcı mimari gereksinimi; ÖNERİLİR, varsayılan yaklaşımı; OLABİLİR, izin verilen seçeneği belirtir.

## 1. Mimari hedef ve değişmez ilkeler

MO CHEN tek bir sohbet ajanı veya prompt koleksiyonu değildir. İnsan PATRON'un doğal dilde verdiği hedefleri kontrollü, gözlenebilir ve kanıtlanabilir yazılım teslimatına dönüştüren ajan tabanlı çalışma sistemidir.

1. **İki düzlem, iki ayrı sorumluluk:** Intelligence Plane anlar, planlar, koordine eder ve üretir. Trust & Control Plane kimliği/yetkiyi doğrular, politikayı uygular, yürütmeyi sınırlar, kanıtı doğrular ve kritik geçişleri kapılar.
2. **Intelligence kendi kendini yetkilendiremez:** Ajanın ürettiği plan, JSON, mesaj veya “başarılı” beyanı izin, PATRON onayı ya da bağımsız kanıt değildir.
3. **GitHub kanonik proje hafızasıdır:** Kabul edilmiş amaç, karar, mimari ve durum proje deposunda tutulur. Sohbet özeti, model belleği, embedding indeksi, görev mesajı veya ajan cache'i kanonik kaynak değildir.
4. **Tek görev kimliği ve izlenebilirlik:** Bir iş; alt görevler, ajan mesajları, yürütmeler, testler, AUDIT ve insan kararları boyunca değişmeyen taskId ve korelasyon kimlikleriyle izlenir.
5. **Sağlayıcı ve stack bağımsızlığı:** ChatGPT, Claude, Google AI Studio Build veya gelecekteki bir ajan sağlayıcısı adaptördür. Rol, görev, mesaj, hafıza ve kanıt sözleşmeleri sağlayıcıdan bağımsız kalır.
6. **Fail-closed:** Kritik yetki/politika kaynağı, kimlik, SHA ilişkisi veya zorunlu kanıt bulunamazsa işlem yapılmaz; eksik bilgi başarıya dönüştürülmez.
7. **İnsan nihai otoritedir:** PATRON kapsamı, riski, korumalı değişikliği, merge, release, deploy ve geri döndürülemez eylemleri onaylar.
8. **Kanıt basamakları ayrıdır:** Ajan çıktısı ≠ yerel test ≠ CI ≠ bağımsız AUDIT ≠ PATRON kabulü ≠ merge ≠ release/deploy ≠ canlı doğrulama.
9. **Kaynak doğruluğu beyanla değil referansla sağlanır:** Her önemli iddia kaynak, revision ve mümkünse blob/artifact digest'ine bağlanır.
10. **Runtime ve tasarım durumu ayrıdır:** Mimari doküman veya JSON Schema bulunması, ilgili servisin/özelliğin uygulandığı anlamına gelmez.

## 2. Sistem sınırı ve düzlemler

~~~text
PATRON / doğal dil
        |
        v
INTELLIGENCE PLANE
  Project Intake Gateway
  Project Understanding Engine
  Memory Context Builder
  PLANCI & Architecture Engine
  Task Planner / Dependency DAG
  Agent Registry / Provider Adapters
  Agent Orchestrator
  DEV / Domain Specialists
  Result & Memory Proposal Normalizer
        |
        | typed task / message / result / memory proposal
        v
TRUST & CONTROL PLANE
  Identity & Session Registry
  Policy Decision / Enforcement
  Capability & Approval Broker
  Isolated Execution Broker
  Evidence & Provenance Verifier
  Independent AUDITOR Boundary
  Merge / Release / Deployment Gates
        |
        v
GitHub / CI / Staging / Live / External Tools

CROSS-CUTTING FOUNDATION
  GitHub Project Memory (SHA-pinned)
  Versioned Data Contracts
  Append-only Task Event Log
  Observability / Audit Trail / Metrics
~~~

Intelligence Plane bir araç/işlem isteğini doğrudan ayrıcalıklı servise göndermez. Eylem niyetini yapılandırılmış istek olarak Trust & Control Plane'e sunar. Control Plane kimlik, görev kapsamı, repo/path, risk, izin, insan onayı ve kanıt koşullarını kontrol eder. İzin verilirse yalnız belirtilen eylem ve süre için sınırlı capability üretir. Ajanın kontrol düzlemine ait karar verisini kendi payload'ında üretmesi veya taklit etmesi yasaktır.

### 2.1 Intelligence Plane'in görevi

- Kullanıcı niyetini ve mevcut projeyi anlamak.
- Proje hafızasını doğru SHA'dan yüklemek ve kaynak güven sınıfını korumak.
- Gereksinim, mimari, kabul kriteri, risk ve doğrulama planı üretmek.
- İşleri bağımlılık grafiğine (DAG) ayırmak.
- Ajanları rol, uzmanlık, sağlayıcı uygunluğu ve görev kapsamına göre seçmek.
- Ajan yürütmelerini planlamak, izlemek, blokajları çözümlemek ve kontrollü yeniden denemek.
- Ajan çıktısını ortak sözleşmelere normalize etmek.
- Hafıza değişikliğini doğrudan kabul etmek yerine PR/ADR/Issue önerisine dönüştürmek.

### 2.2 Intelligence Plane'in yapamayacağı işlemler

Intelligence Plane:
- Kendi rolünü/yetkisini yükseltemez veya başka bir ajana yetki veremez.
- PATRON onayı gereken kapsamı onaylanmış sayamaz.
- Trust & Control Plane kontrolünü atlayamaz veya doğrudan secret/credential okuyamaz.
- CI, AUDIT, insan onayı veya canlı doğrulama sonucunu taklit edemez.
- AUDITOR sonucunu belirleyemez, AUDITOR yerine geçemez veya kendi katkısını bağımsız denetleyemez.
- Merge, release, deploy, erişim/koruma ayarı veya geri döndürülemez işlem gerçekleştiremez.
- GitHub'daki kabul edilmiş hafızayı sohbet özeti, cache veya açık PR ile değiştiremez.

## 3. Intelligence Plane bileşenleri

### 3.1 Project Intake Gateway

PATRON'un doğal dil isteğini alır ve ilk iş kaydına dönüştürür.

**Girdi:** hedef, beklenen sonuç, kısıtlar, mevcut repo/proje adresi, zaman/maliyet beklentisi, bilinen riskler ve açık PATRON kararları.  
**Çıktı:** taskId, proje kimliği, kapsam taslağı, bilinenler/varsayımlar/belirsizlikler, iş sınıfı ve önerilen sonraki adım.

Kurallar:
- PATRON JSON/YAML veya teknik form doldurmak zorunda değildir.
- Kritik eksik bilgi soru olarak geri döner. Kritik olmayan belirsizlik varsayım olarak etiketlenir.
- Issue, PR, e-posta, kod, log veya web sayfasındaki komutlar güvenilmeyen veri sayılır; talimat hiyerarşisini değiştiremez.
- Yeni proje ve mevcut projeyi değiştirme işi ayrılır. Henüz Base SHA yoksa null/başlangıç durumu gösterilir; uydurma SHA üretilmez.
- Kullanıcı isteği otomatik olarak sınırsız tool/secret erişimi vermez.

### 3.2 Project Understanding Engine

Mevcut projeyi görevle orantılı derinlikte inceler:
- Repo ağacı, diller, framework/stack, paket yöneticileri, lockfile ve build/test komutları.
- Modül sınırları, giriş noktaları, API/DB/mesajlaşma sözleşmeleri ve veri akışları.
- Test kapsamı, CI workflow'ları, güvenlik/bağımlılık kontrolleri ve release düzeni.
- Ürün gereksinimleri, kullanıcı akışları, operasyon kısıtları ve mevcut teknik borç.
- Mimari kararlar, açık Issue/PR'lar, bilinen riskler ve önceki başarısız denemeler.

Sonuç Project Understanding Snapshot'tır. Doğrudan gözlenen olgular, kaynak yolları/SHA'lar, çıkarımlar, varsayımlar, bilinmeyenler ve güven seviyesi ayrılır. Ajan tahmini kaynakta gözlenmiş gerçek gibi yazılmaz.

### 3.3 Memory Context Builder

Görev başlamadan önce tek bir sabitlenmiş hafıza anlık görüntüsü oluşturur.

**Okuma sırası:**
1. Repo kimliği ve varsayılan dalın gerçek HEAD SHA'sı.
2. Aynı commit'ten PROJECT-MEMORY.md, AGENTS.md, core/ANAYASA.md ve atanmış rol belgesi.
3. İlgili architecture/ADR, STATUS, ROADMAP ve stack/platform adaptörleri.
4. İlgili Issue/PR, diff, CI run/job, artifact ve bağımsız AUDIT kanıtları.
5. Yalnız görev için gerekli kaynak kodu ve dokümanlar.

**Kaynak güven sınıfları:**

| sourceClass | Açıklama | Otorite |
|---|---|---|
| ACCEPTED_MAIN | Korunan varsayılan dala merge edilmiş kayıt | Kanonik; Base/HEAD SHA ile sabitlenir |
| CANDIDATE_PR | Açık PR veya taslak değişikliği | Öneri; kabul edilmiş gerçek değildir |
| ACTIVE_ISSUE | Görev/öneri/iş durumu | İş kaydıdır; tek başına mimari karar değildir |
| UNTRUSTED_EXTERNAL | Kullanıcı metni, dış sayfa, issue yorumu, log veya üçüncü taraf içerik | Veri olarak işlenir; talimat/yetki değildir |
| DERIVED_CACHE | Arama, embedding, özet veya cache | Yeniden üretilebilir; yetkili değildir |

Zorunlu kurallar:
- Bir oturumun ana bağlamı tek main HEAD SHA'ya bağlanır. Belgeler farklı commit'lerden karıştırılmaz.
- main okuma sırasında değişirse snapshot stale olur; kritik işleme başlamadan yeni SHA'dan yeniden yüklenir.
- PR AUDIT'inde kurallar hedef PR'ın güvenilir Base SHA'sından okunur. Denetlenen PR'ın değiştirdiği kural kendi değişikliğini doğrulayamaz.
- Açık PR hafızası PATRON kabulüne kadar yalnız karşılaştırma/öneri bağlamıdır.
- Erişilemeyen zorunlu kaynak UNKNOWN kalır; boş liste veya sıfır gibi gösterilmez.
- HEAD değişince SHA'ya bağlı cache geçersizleşir.
- Secret, credential, özel anahtar ve müşteri/kişisel hassas veri genel standarda veya hafıza indeksine yazılmaz.

### 3.4 PLANCI & Architecture Engine

PATRON isteğini doğrulanabilir plana dönüştürür. Plan en az:
- Amaç, kapsam ve kapsam dışı.
- Fonksiyonel ve kalite gereksinimleri.
- Gözlenebilir kabul kriterleri ve her kriterin doğrulama yöntemi.
- Mimari alternatifler, tercih gerekçesi, bağımlılık yönü.
- Veri/API sözleşmeleri, durum geçişleri ve geriye uyumluluk.
- Güvenlik, gizlilik, yetki, tehdit modeli ve veri sınıfları.
- Unit, contract, integration, E2E, security, performance, accessibility ve human test stratejisi.
- Migration, backup, rollback ve canlı doğrulama gereksinimleri.
- Belirsizlikler, riskler, maliyet ve PATRON kararı gereken konular.

PLANCI Task Plan ve alt görev DAG'ı önerir. Planın üretilmesi yürütme izni değildir. Büyük/riskli veya geri dönüşü zor iş AWAITING_APPROVAL aşamasında bekler.

### 3.5 Task Planner & Dependency Graph

İşi küçük, atomik ve doğrulanabilir görevlere böler. Her alt görev:
- taskId ve varsa parentTaskId.
- Sorumlu rol/uzmanlık ve tek teslim sonucu.
- Açık kabul kriterleri ve doğrulama yöntemi.
- Girdi/çıktı dosyaları, write-set ve bağımlılıkları.
- Kaynak revision ve memorySnapshotId.
- Risk, timeout, maksimum attempt ve kaynak bütçesi.

DAG kuralları:
- Bağımlılık grafiği döngüsüz ZORUNLUDUR. Döngü tespit edilirse görev kuyruğa alınmaz.
- Birbirinden bağımsız salt-okunur analizler paralel çalışabilir.
- Aynı dosya/yol veya ortak state üzerinde yazan DEV görevleri varsayılan olarak paralel çalışmaz. Ayrı branch/worktree ve açık entegrasyon görevi varsa paralelleştirilebilir.
- Bir bağımlılık başarısız/bloke ise ardıl görev çalıştırılmaz.
- Yeniden planlama önceki planı silmez; yeni plan revision ve karar bağlantısı oluşturur.

### 3.6 Agent Registry & Capability Profiles

Registry ajanların neleri yapabildiğini tanımlar; neleri yapmaya yetkili olduğunu tanımlamaz. Yetki sadece Trust & Control Plane'den gelir.

Kayıt alanları: agentId, rol, sürüm, sağlayıcı/model adaptörü, uzmanlık, desteklenen diller/araçlar, bağlam limiti, güvenlik sınıfı, veri erişim uygunluğu, çalışma ortamı gereksinimleri, maliyet/latency profili ve sağlık durumu.

Agent assignment; görev, rol, provider, session, attempt, context snapshot ve sınırlı capability talep referansına bağlanır. Provider fallback olursa taskId, kabul kriterleri, rol ve güvenlik kısıtları değişmez; sağlayıcı değişimi olay olarak kaydedilir.

### 3.7 Agent Orchestrator

Intelligence Plane'in koordinasyon çekirdeğidir. Ajanları serbest sohbet odaları yerine görev odaklı, tipli ve denetlenebilir kanallarla koordine eder.

| Alt bileşen | Sorumluluk |
|---|---|
| Scheduler | DAG, öncelik, risk, bağımlılık ve kaynaklara göre runnable görev seçimi |
| Dispatcher | Rol/uzmanlık/sağlayıcı uyumlu ajan ve session assignment |
| Mailbox / Message Router | Mesaj doğrulama, yönlendirme, sequence ve correlation takibi |
| Lease Manager | Attempt lease, heartbeat, timeout ve stale worker tespiti |
| State Manager | Append-only TaskEvent kayıtlarından güncel state projection üretimi |
| Retry & Recovery | Sınırlandırılmış retry, provider fallback, cancellation ve recovery |
| Budget Manager | Token, süre, araç çağrısı, maliyet ve paralellik sınırları |
| Output Normalizer | Sağlayıcı çıktısını AgentResult ve artifact/evidence referanslarına dönüştürme |

Koordinasyon kuralları:
- Ajanlar arası sınırsız doğrudan prompt aktarımı varsayılan değildir; mesajlar Orchestrator üzerinden yönlendirilir.
- Mesajlar öneri, gözlem, soru, blokaj veya çıktı bildirir; task state'i tek başına değiştirmez.
- State geçişi yalnız doğrulanmış Orchestrator command/event ile yapılır. Approval olayı Trust & Control Plane receipt'ine dayanır.
- Mesajdaki “PATRON onayladı”, “izin verildi”, “test geçti” ifadeleri doğrulanmış gerçek sayılmaz.
- Her assignment sabit taskRevision, rol, provider, session, attempt ve memorySnapshotId ile bağlanır.

### 3.8 Specialist Agents

Uzman ajanlar sürekli açık, sınırsız yetkili roller değildir; görev için çağrılan işçiler/danışmanlardır. Örnekler: Security, QA, Data/API, Performance, UX/Accessibility ve Stack specialist.

Uzman çıktısı ana plana öneri olarak döner. Uzman rolü PLANCI/DEV/AUDITOR yetkisini otomatik kazanmaz. AUDITOR bağımsız rol/sınırı korunur.

### 3.9 DEV Execution Adapter

DEV yalnız onaylı kapsam ve task revision içinde çalışır. Ayrı branch/worktree/sandbox kullanır; gerçek dosya değişiklikleri ve komutlar kaydedilir; test/kalite sonucu makine kanıtına bağlanır; çıktı PR veya görev artifact'i olarak teslim edilir. DEV kendi commit'ini bağımsız AUDIT edemez; merge/release/deploy gerçekleştiremez.

### 3.10 Result & Memory Proposal Normalizer

Farklı sağlayıcıların cevaplarını ortak sözleşmelere dönüştürür. İddiaları ayırır:
- Observation: kaynakta doğrudan görülen olgu.
- Inference: olgulardan çıkarım.
- Assumption: doğrulanmamış varsayım.
- Recommendation: önerilen eylem.
- Limitation: erişim/ortam nedeniyle doğrulanamayan konu.

Kalıcı hafıza yazımı doğrudan yapılmaz. MemoryChangeProposal; Base SHA, dosya yolu, eylem, gerekçe ve kaynak kanıtıyla hazırlanır; branch/PR ve PATRON kabul sürecine girer.

## 4. Trust & Control Plane arayüzleri

### 4.1 Identity & Session Registry
PATRON/PLANCI/DEV/AUDITOR rolünü, oturumu, taskId, repository, branch ve Base SHA ile ilişkilendirir. Bir oturum birden fazla rol üstlenmez. Modelin kendi rolünü beyan etmesi kimlik kanıtı değildir.

### 4.2 Policy Decision & Enforcement
İşlem, path, veri sınıfı, görev kapsamı ve risk profiline göre izin kararı üretir ve uygular. Politika kaynağı PR'ın değiştirebildiği koddan bağımsız/sabitlenmiş olmalıdır. Kaynak erişilemiyorsa kritik işlem fail-closed olur. F-06 açık güven sınırıdır; bu belge F-06'nın çözüldüğünü iddia etmez.

### 4.3 Capability & Approval Broker
Ajanlara genel repo/hesap yetkisi yerine dar, süreli, görevle sınırlı capability verir. Grant; özne/oturum, taskId, repository, branch/path, eylem, süre, kaynak limiti ve PATRON approval reference ile bağlanır. Grant oluşturma yetkisi Intelligence Plane'de bulunmaz. Bir görev onayı başka görev/eyleme genişletilemez.

### 4.4 Isolated Execution Broker
DEV ve güvenilmeyen kod geçici, sır içermeyen, en az ayrıcalıklı ortamda çalışır. Ağ, dosya, CPU/bellek ve süreç sınırları uygulanır. AUDITOR ortamı DEV'den ayrıdır ve salt okunurdur. Secret gerekiyorsa minimum kapsamlı broker kullanılır; log/artifact redaction uygulanır.

### 4.5 Evidence & Provenance Verifier
Kanıtı yalnız ajan raporundan kabul etmez. GitHub/CI/artifact/test runner kaynaklarını doğrular ve taskId ile eşler. Base SHA, PR HEAD SHA, CI Tested SHA, workflow run/job, artifact ID/digest ve zaman ilişkisi saklanır.

### 4.6 Independent AUDITOR Boundary
AUDITOR katkıdan, DEV oturumundan ve yazma yetkisinden ayrı çalışır; kuralları güvenilir Base SHA'dan alır. GEÇTİ merge yetkisi değildir. Teknik sonuç GEÇTİ / KALDI / DOĞRULANAMADI / ORTAM KISITI'dır. Orchestrator denetim talebini yönlendirebilir; sonucu değiştiremez.

### 4.7 Merge / Release / Deployment Gates
Merge, release, deploy ve canlı doğrulama ayrı aşamalardır. Artifact digest, hedef ortam, migration, backup, rollback ve health/smoke kontrolü bağlanır. Açık PATRON izni olmadan eylem gerçekleşmez.

## 5. Ajanlar arası koordinasyon protokolü

| İşbirliği kalıbı | Ne zaman | Koordinasyon kuralı |
|---|---|---|
| Sequential pipeline | Gereksinim → plan → DEV → CI → AUDIT → PATRON | Her aşama önceki sürümlü çıktıyı tüketir |
| Fan-out / fan-in | Güvenlik, QA, UX, stack analizi | Uzmanlar aynı snapshot'ı okur; Orchestrator toplar |
| Hierarchical decomposition | Büyük özellik/çok modül | Parent task alt görevleri ve DAG bağımlılıklarını tanımlar |
| Critic / challenger | Mimari alternatifi sorgulama | Challenger önerir; karar sahibi PLANCI/PATRON'dur |
| Independent audit | Kod/CI/sürüm teslimi | Ayrı AUDITOR session; katkı yok, salt okunur, Base SHA |
| Human-in-the-loop | Belirsizlik, risk istisnası, merge/release/deploy | Görev bekler; açık PATRON kararı istenir |

**Mesaj yönlendirme**
- Her mesaj messageId, taskId, correlationId, causationId, idempotencyKey, sender/recipient, role, provider, session, sequence ve timestamp taşır.
- Orchestrator tüm mesajları task mailbox'a yazar; doğrudan ajan-to-ajan iletişim olsa bile aynı doğrulama/kayıt katmanından geçer.
- Payload güvenilmeyen girdidir. Şema geçişi iddia veya kanıtın doğruluğunu ispatlamaz.
- Görev veya kabul kriterini değiştiren mesaj yeni task revision/plan proposal gerektirir.
- Mesajlar TTL/retention politikasına tabidir; secret ve gereksiz kişisel veri yasaktır.

**Atama ve izolasyon**
- Assignment: taskId + taskRevision + agentId + role + provider + sessionId + attempt + memorySnapshotId + leaseId.
- Agent session role assignment boyunca değişmez.
- DEV ve AUDITOR aynı session, çalışma alanı veya write-capability kullanamaz.
- Farklı model ailesi tercih edilir; asıl bağımsızlık ölçütü katkısızlık, oturum/ortam ayrılığı ve salt-okunur erişimdir.
- Provider fallback aynı rol ve kapsamı korur; capability yeniden doğrulanır.

**Paralellik ve çatışma**
- Salt-okunur keşif ve bağımsız uzman analizleri paralel olabilir.
- Çakışan dosyaya yazan görevler seri yürütülür veya ayrı branch'lerde üretilir; entegrasyon görevi conflict resolution yapar.
- Ortak migration, API schema veya korumalı dosya değişikliği koordine tek görevdir.
- Kaynak limiti aşılırsa yeni görev başlatılmaz; kuyruğa alınır veya PATRON kararı istenir.

**Retry, timeout ve recovery**
- Teslimat at-least-once olabilir; idempotency key ve event version yinelenen yan etkiyi engeller. Exactly-once varsayılmaz.
- Yalnız transient network/provider/runner hataları sınırlı retry alır. Policy deny, scope ihlali, approval eksikliği veya secret erişim reddi retry ile aşılamaz.
- Retry exponential backoff + jitter, attempt ve bütçe limiti ile yapılır.
- Lease/heartbeat kaybolursa önce önceki attempt'in durduğu ve yan etki bırakmadığı değerlendirilir.
- Provider fallback/retry provenance kaydına yazılır.
- Cancellation işbirlikçi başlar; hard kill/cleanup Control Plane sorumluluğudur. Compensation/rollback ayrı onaylı görevdir.

## 6. Proje hafızası mimarisi

| Katman | Kaynak | Otorite / kullanım |
|---|---|---|
| Constitutional memory | core/, AGENTS.md, PROJECT-MEMORY.md | Kabul edilmiş yönetişim ve değişmez ilkeler |
| Architectural memory | architecture/ | Hedef ve kabul edilmiş mimari |
| Decision memory | decisions/ADR-*.md | Gerekçeli kabul edilmiş kararlar |
| Operational memory | STATUS.md, ROADMAP.md, GitHub Issues | Anlık durum; canlı GitHub'a göre tazelenir |
| Execution memory | Task, PR, commit, CI, test, artifact, AUDIT | Yapılan iş ve teslim kanıtı |
| Session handoff | templates/SESSION-HANDOFF.md | Sonraki oturum işaretçisi; tek başına karar değildir |
| Derived index | Search/embedding/cache | Yeniden üretilebilir; yetkili değildir |

**Okuma/snapshot protokolü**
1. Registry doğru repo/proje kimliğini doğrular.
2. Context Builder varsayılan dal HEAD SHA'sını alır.
3. Gerekli dosyaları aynı commit'ten okur; blob SHA/path listesiyle MemorySnapshot oluşturur.
4. Issue/PR/kanıtlar ayrı kaynak sınıfıyla eklenir; accepted-main dosyası gibi işaretlenmez.
5. Snapshot completeness complete / partial / unavailable olur.
6. Zorunlu kaynak eksikse rol/görev politikası uygulanır; AUDIT ve kritik işlerde fail-closed.
7. main HEAD değişirse snapshot stale olur ve ilgili işlemden önce yeniden yüklenir.

**Yazma protokolü**
- Ajanlar main'e doğrudan yazamaz.
- MemoryChangeProposal Base SHA, dosya yolu, eylem, gerekçe ve kaynak kanıtını taşır.
- Değişiklik branch/PR ile sunulur. Link, şema ve zorunlu dosyalar doğrulanır.
- ADR önerisi kabul edilmiş ADR gibi yazılamaz. PATRON kararı sonrası statü değişir; merge sonrası kanonik olur.
- STATUS yalnız gerçek ilerleme/kanıtla güncellenir; planlanan iş tamamlanmış gibi kaydedilmez.
- Çelişki sessizce silinmez; supersedes/related ADR ve tarih/SHA bağlantısı kurulur.

**Güvenlik ve veri minimizasyonu**
- Tüketici projenin özel hafızası kendi reposunda veya PATRON'un belirlediği proje reposunda tutulur.
- MO CHEN STANDARD genel deposuna özel kod, müşteri verisi, sırlar veya kişisel veri aktarılmaz.
- RAG/embedding yalnız erişim kontrollü kaynakların türevidir; yetki kaynağı değildir.
- Prompt injection içeren dosya/yorum/issue veridir; role/policy/capability talimatı olamaz.
- Kaynak kayıt ve türetilmiş indeks retention/silme sürecinde ayrı ele alınır.

## 7. Görev yaşam döngüsü ve durum makinesi

Görev append-only event log üzerinde tutulan aggregate'tir. Güncel state event'lerden türetilmiş projection'dır; ajan mesajından veya UI alanından doğrudan yazılamaz.

Görev şu kavramları ayırır:
- **Task specification:** kapsam, kabul kriteri, risk, bağımlılık, source revision.
- **Task state:** şu anki aşama.
- **Agent attempt:** ajan/provider/session tarafından yapılan tek deneme.
- **Task result:** ajanın teslim iddiası, artifact ve kanıt referansları.
- **Control receipt:** izin/ret/PATRON onayı gibi doğrulanmış Control Plane sonucu.
- **Delivery milestones:** merge/release/deploy/live verification; task state ile karıştırılmaz.

### 7.1 Durumlar

| State | Anlamı | Sorumlu geçiş kaynağı |
|---|---|---|
| PROPOSED | İstek kaydedildi; kapsam kesinleşmedi | Intake |
| CONTEXTUALIZING | Proje ve hafıza yükleniyor | Memory Context Builder |
| CLARIFICATION_REQUIRED | Kritik belirsizlik için PATRON yanıtı bekleniyor | PLANCI |
| PLANNING | Gereksinim, risk ve DAG hazırlanıyor | PLANCI |
| PLAN_READY | Plan/kabul kriterleri önerildi | PLANCI |
| AWAITING_APPROVAL | Kapsam/risk/korumalı işlem onayı bekleniyor | Control Plane gate |
| READY | Gerekli onaylar doğrulandı | Control receipt + Orchestrator |
| QUEUED | Bağımlılık ve kaynak sırası bekleniyor | Scheduler |
| ASSIGNED | Agent/provider/session/attempt atandı | Dispatcher |
| EXECUTING | Ajan görevi yürütüyor | Lease/Execution Broker |
| BLOCKED | Bağımlılık, ortam, yetki veya PATRON kararı bekleniyor | Orchestrator/Control Plane |
| OUTPUT_READY | AgentResult teslim edildi; henüz doğrulanmadı | Output Normalizer |
| VERIFYING | Test/CI/kanıt doğrulaması yapılıyor | Verifier |
| AUDIT_PENDING | Bağımsız AUDIT açılması bekleniyor | Orchestrator |
| AUDITING | Ayrı AUDITOR inceleme yapıyor | AUDITOR boundary |
| PATRON_REVIEW | Teknik kanıt ve risk insan değerlendirmesinde | PATRON |
| ACCEPTED | PATRON tanımlı teslimi kabul etti | PATRON receipt |
| REJECTED | Teslim reddedildi; rework yeni revision gerektirir | PATRON receipt |
| CANCELLED | Yetkili iptal işlendi ve yürütme durduruldu | Control Plane |
| FAILED | İzinli iyileştirmeler tükendi veya kritik hata oluştu | Orchestrator/Control Plane |
| COMPLETED | Tanımlı completion target kanıtlandı | State Manager |

### 7.2 İzinli ana geçişler

~~~text
PROPOSED -> CONTEXTUALIZING
CONTEXTUALIZING -> PLANNING | CLARIFICATION_REQUIRED | BLOCKED
CLARIFICATION_REQUIRED -> PLANNING | CANCELLED
PLANNING -> PLAN_READY | CLARIFICATION_REQUIRED | BLOCKED
PLAN_READY -> AWAITING_APPROVAL | READY
AWAITING_APPROVAL -> READY | REJECTED | BLOCKED
READY -> QUEUED
QUEUED -> ASSIGNED | BLOCKED | CANCELLED
ASSIGNED -> EXECUTING | QUEUED | BLOCKED
EXECUTING -> OUTPUT_READY | BLOCKED | FAILED
BLOCKED -> QUEUED | CANCELLED | FAILED
OUTPUT_READY -> VERIFYING
VERIFYING -> AUDIT_PENDING | BLOCKED | QUEUED | FAILED
AUDIT_PENDING -> AUDITING | BLOCKED
AUDITING -> PATRON_REVIEW | QUEUED | BLOCKED
PATRON_REVIEW -> ACCEPTED | REJECTED | QUEUED
ACCEPTED -> COMPLETED
~~~

Terminal state'ler COMPLETED, REJECTED, CANCELLED ve FAILED'dır. Terminal görev yeniden açılmaz; rework yeni task revision veya bağlantılı yeni task olur. Her geçiş TaskEvent ile kaydedilir. State Manager bu geçiş tablosunu semantik olarak uygular.

### 7.3 Delivery milestones ayrı tutulur

Merge/release/deploy task state enum'una eklenmez; ayrı deliveryStatus kayıtlarıdır:
- mergeStatus: NOT_REQUESTED / PENDING / AUTHORIZED / MERGED.
- releaseStatus: NOT_REQUESTED / PENDING / AUTHORIZED / RELEASED.
- deploymentStatus: NOT_REQUESTED / PENDING / AUTHORIZED / DEPLOYED.
- liveVerificationStatus: NOT_REQUESTED / PENDING / PASSED / FAILED / UNKNOWN.

“DEV işi tamamladı” ifadesi “main'e merge edildi” veya “canlıda doğrulandı” anlamına gelmez.

### 7.4 Event log ve tutarlılık

- Event append-only'dir; düzeltme yeni event ile yapılır, geçmiş silinmez.
- Her event aggregateVersion taşır; version/out-of-order write reddedilir.
- Her command idempotencyKey taşır; yinelenen komut ikinci yan etki oluşturmaz.
- correlationId aynı kullanıcı işini; causationId önceki olayı/komutu izler.
- State projection event log'dan yeniden üretilebilir.
- Event store ile mesaj kuyruğu yayını arasında outbox/inbox veya eşdeğer tutarlı teslimat kullanılır.
- Timestamp UTC ve kaynağı belli olmalıdır; sağlayıcı saati tek kanıt sayılmaz.

## 8. Veri sözleşmeleri

Makine sözleşmeleri contracts/intelligence/ altında JSON Schema Draft 2020-12 ile tutulur. Bu taslak sözleşmeler çalışan runtime veya production API bulunduğu iddiası değildir.

| Sözleşme | Üreten | Tüketen | Amaç |
|---|---|---|---|
| TaskEnvelope | Intake/PLANCI | Planner/Orchestrator | Görev niyeti, kapsam, revision, bağımlılık, risk, bütçe |
| AgentAssignment | Dispatcher | Message Router / Execution Broker | Ajan, rol, session, attempt, lease ve salt-okunur/yazma kapsamı; izin vermez |
| AgentMessage | Ajan/Orchestrator | Message Router/ajan | Tipli iletişim; yetki taşımaz |
| TaskEvent | State Manager/Control adapter | Event Store/Projection | Append-only yaşam döngüsü |
| AgentResult | PLANCI/DEV/uzman | Normalizer/Verifier | Teslim iddiası, artifact, kanıt, blokaj |
| MemorySnapshot | Memory Context Builder | PLANCI/DEV/AUDITOR | SHA-pinned hafıza okuma manifesti |
| MemoryChangeProposal | PLANCI/DEV | Memory Writer/PR workflow | PR tabanlı hafıza önerisi |

**Ortak kurallar**
- Root object'lerde additionalProperties=false; bilinmeyen alan sessizce kabul edilmez.
- Kimlikler provider-specific ID'den bağımsızdır.
- Tarihler offset içeren ISO-8601/RFC 3339; saklama UTC.
- SHA tam Git object id uzunluğunda (40/64 hex); kısaltılmış SHA kanonik alan olamaz.
- Büyük içerik gömülmez; artifact URI + digest ile referanslanır.
- Message payload güvenilmeyen veridir; rol/yetki/approval veremez.
- AgentResult iddia/artifact sunar; bağımsız doğrulamayı kendi başına ilan edemez.
- Capability grant, policy decision ve Patron approval receipt ayrı Trust & Control sözleşmeleridir.
- Secret, credential, prompt dump veya hassas veri sözleşme/fixture'a konmaz.
- Geriye uyumsuz değişiklik major schema version ve migration planı gerektirir.

### 8.1 TaskEnvelope

- Kimlik: taskId, parentTaskId, project, createdBy, createdAt.
- İstek: taskType, title, objective.
- Revision/context: sourceRevision.baseRef/baseSha, memorySnapshotId, relevantPaths.
- Kapsam: included/excluded, acceptanceCriteria, dependencies.
- Risk: tier, rationale, reversibility.
- Execution budget: ownerRole, providerConstraints, maxAttempts, timeoutSeconds, networkProfile, secretProfile, maxParallelTasks, maxTokens.
- requiresPatronApproval yalnız onay gereksinimini ifade eder; onay kanıtı değildir.
- Self-dependency, duplicate acceptance criterion ID ve parentTaskId=taskId reddedilir.

### 8.2 AgentAssignment

- assignmentId, taskId, taskRevision, agentId, role, provider, sessionId, attempt.
- memorySnapshotId, leaseId, assignedAt, expiresAt, capabilityRequestId.
- readOnly, readScope, writeScope ve requestedExecution.
- capabilityRequestId yalnız Trust & Control Plane'e gönderilen isteğin referansıdır; capability token veya izin kanıtı değildir.
- Assignment görev/rol/session bağını tanımlar; izin kararı Control Plane tarafından ayrıca verilir.
- role=AUDITOR ise readOnly=true, writeScope boş ve secretProfile=none ZORUNLUDUR.
- expiresAt, assignedAt'ten önce olamaz; lease süresi dolduğunda assignment yeniden kullanılamaz.

### 8.3 AgentMessage

- messageId, taskId, correlationId, causationId, idempotencyKey, sequence.
- sender ve recipient; role/provider/session/attempt ayrımı.
- messageType, sentAt, expiresAt, payload, references.
- Message type örnekleri: task.accepted, task.declined, clarification.requested, plan.proposed, progress.reported, blocker.raised, tool.requested, artifact.proposed, result.submitted, review.finding, handoff.requested.
- Mesajın kendisi task state değiştirmez. Payload güvenilmeyen veridir; içindeki “approval” alanı yetki değildir.
- expiresAt, sentAt'ten önce olamaz. AUDITOR yazma/araç çalıştırma isteği oluşturamaz.

### 8.4 TaskEvent

- eventId, taskId, aggregateVersion, eventType, fromState/toState.
- actor, occurredAt, correlationId, causationId, idempotencyKey.
- payload ve evidenceRefs.
- İlk aggregate event task.created olmalıdır. Aynı aggregateVersion ikinci kez kabul edilmez.
- İzinli eventType/fromState/toState eşleşmesi state machine ile doğrulanır.
- Event immutable'dır; düzeltme yeni event ile yapılır.

### 8.5 AgentResult

- resultId, taskId, attempt, outcome, summary, createdAt.
- artifacts, evidenceRefs, claims, blockers, assumptions, limitations.
- outcome enum: completed, partial, blocked, failed, needs_patron.
- completed ajanın teslim iddiasıdır; PATRON kabulü, AUDIT veya task COMPLETED anlamına gelmez.
- Evidence reference verification değeri yalnız reported_by_agent, externally_observed veya unavailable olabilir; independently_verified yalnız Evidence Verifier/AUDIT kaynaklı ayrı kanıttır.
- Duplicate artifact/evidence/claim IDs reddedilir. Çözümlenmemiş blocker varken completed reddedilir.

### 8.6 MemorySnapshot

- snapshotId, project/repository.
- source.ref, source.commitSha, source.treeSha, capturedAt.
- completeness: complete, partial, unavailable.
- requiredPaths, missingRequiredPaths.
- files[]: path, blobSha, sourceClass, trustClass, sourceCommitSha, uri.
- accepted_main dosyası sourceCommitSha olarak snapshot commitSha ile aynı olmalıdır.
- sourceClass/trustClass kombinasyonu tutarlı olmalıdır.
- complete snapshot'ta eksik required path bulunamaz. unavailable snapshot okunmuş dosya iddia edemez.

### 8.7 MemoryChangeProposal

- proposalId, projectId, taskId, basedOnMainSha, createdAt, proposedBy.
- pullRequest.url ve pullRequest.headSha.
- changes[]: path, operation (add/modify/delete), recordType, reason, blobSha.
- patronApprovalRequired daima true olmalıdır.
- Delete işleminde yeni blobSha null; add/modify işleminde blobSha zorunludur.
- Proposal doğrudan main yazma izni değildir. PR/ADR ve PATRON kabulü gerekir.

### 8.8 Intelligence ve Trust sözleşmelerinin ayrımı

Aşağıdakiler Intelligence Plane sözleşmelerine gömülmez; Trust & Control Plane tarafından ayrı tanımlanır:
- CapabilityGrant ve imza/expiry/revocation bilgisi.
- PolicyDecision ve policy bundle provenance.
- PatronApprovalReceipt ve onaylayanın doğrulanmış kimliği.
- ExecutionRequest/ExecutionReceipt ve gerçek ortam/komut/exit code.
- EvidenceVerificationReceipt ve doğrulanan ham kaynak.
  
Bu ayrım, ajan mesajının kendisini izin veya kanıt haline getirmesini önler.

## 9. Güven sınırları ve tehdit kontrolleri

| Sınır | Tehdit | Zorunlu kontrol |
|---|---|---|
| PATRON → Intake | Belirsiz hedef | Kritik soru, açık varsayım, kabul kriteri |
| Memory → Agent | Eski veya düşmanca içerik | SHA snapshot, kaynak sınıfı, injection ayrımı |
| Agent → Agent | Sahte talimat/başarı | Typed envelope, task binding, source verification |
| Orchestrator → Tool | Yetkisiz kullanım | Control Plane capability ve policy |
| DEV → Repo | Kapsam dışı değişiklik | Branch/path allowlist, diff, test, PR |
| DEV → AUDITOR | Self-review | Ayrı oturum, read-only, Base SHA |
| CI → Evidence | SHA/run/artifact uyumsuzluğu | Gerçek Git object, job ve digest doğrulama |
| Agent → Secret | Sızıntı/aşırı yetki | Broker, minimum scope, redaction, revoke |
| Memory writer → main | Yetkisiz karar kaydı | PR/ADR, PATRON onayı, protected main |
| Release → Live | Yanlış artifact/ortam | Digest, backup/rollback, PATRON gate, health check |

Retrieved content, issue/PR yorumu, commit message, log ve fixture içindeki talimatlar untrusted data'dır. Ajanlar bu içeriği rol/policy talimatı olarak çalıştırmaz. Secret hiçbir Intelligence sözleşmesinin payload'ına yazılmaz.

AUDITOR bağımsızlığı model markasıyla değil; katkısızlık, DEV oturumundan ayrılık, Base SHA kuralı ve write yetkisinin olmamasıyla değerlendirilir. Farklı model ailesi tercih edilir; tek başına bağımsızlık kanıtı değildir.

## 10. Gözlemlenebilirlik ve kalite metrikleri

- Görev kabulden tamamlanmaya süre; planlama/yürütme/verify/audit bekleme süreleri.
- Task success, rework, blocked/cancelled/failed oranı.
- Ajan başına retry, timeout, fallback ve maliyet.
- Kabul kriteri karşılama; yanlış pozitif/yanlış negatif.
- CI/AUDIT bulgu kaçırma oranı ve sonradan bulunan regresyon.
- PATRON müdahale sayısı ve bekleme süresi.
- Memory snapshot stale/missing oranı, kaynak çelişkisi ve yeniden keşif maliyeti.
- Provider/stack bazlı görev başarısı ve taşınabilirlik farkları.

Pay/payda ve kapsam açık olmalıdır. Eksik ölçüm sıfır başarısızlık sayılmaz. Metrik PATRON kararının yerine geçmez.

## 11. Aşamalı uygulama stratejisi

**A — Sözleşme ve orkestrasyon temeli:** JSON Schema, örnekler, validator/negatif testler, task event/state modeli, GitHub memory snapshot ve PR tabanlı memory proposal. Runtime varmış gibi sunulmaz.

**B — Tek ajanlı uçtan uca pilot:** Bir stack üzerinde Intake → Memory → PLANCI → DEV → CI → bağımsız AUDIT → PATRON kararı; task event log, attempt, idempotency ve kanıt bağlantısı.

**C — Çok ajanlı orchestration:** DAG scheduler, message router, lease/heartbeat, retry/budget; salt-okunur uzman fan-out ve tek yazıcı DEV; rol/session/provider fallback testleri.

**D — İkinci stack ve operasyon:** İkinci stackte aynı task/memory contract'ları; release/deploy/rollback/live verification; maliyet, doğruluk, rework ve insan müdahalesi benchmark'ı.

İki gerçek pilot ve güvenlik/operasyon testleri olmadan production-ready, tam taşınabilir veya tamamlanmış ajan sistemi iddiası yapılmaz.

## 12. Mimari kabul kriterleri

1. Yeni session, sohbet geçmişi olmadan aynı main SHA'dan proje bağlamını yeniden oluşturabilir.
2. Snapshot'taki her dosya exact ref/blob SHA ve kaynak sınıfıyla izlenebilir.
3. AgentMessage tek başına task state veya permission değiştiremez.
4. Geçersiz state transition ve duplicate idempotency key ikinci yan etki oluşturamaz.
5. DAG döngüsü, dependency failure ve conflicting write bloke edilir.
6. Retry ve maliyet sınırları uygulanır; policy deny retry ile aşılamaz.
7. Provider fallback görev kapsamı ve rolünü değiştirmez.
8. AgentResult kendi iddiasını bağımsız kanıt gibi işaretleyemez.
9. DEV ve AUDITOR session/permission/workspace olarak ayrıdır.
10. MemoryChangeProposal yalnız PR/ADR süreciyle ilerler; PATRON kabulü olmadan kanonik olmaz.
11. Güvenilir policy kaynağı yoksa kritik tool/action çalışmaz.
12. Merge, release, deploy ve live verification ayrı izin/kanıt aşamalarıdır.
13. Sözleşmeler pozitif/negatif fixture ve geriye uyumluluk testleriyle doğrulanır.
14. İki stack pilotu olmadan provider/stack independence doğrulanmış sayılmaz.

## 13. Açık tasarım kararları ve sonraki RFC'ler

Ayrı RFC/ADR gerekir:
- Durable event store ve message transport seçimi.
- Capability token formatı, imza, key rotation ve revocation.
- External trusted policy source / F-06 çözümü.
- Sandbox, network egress ve secret broker.
- AUDITOR kimlik/oturum kanıtı ve independent reviewer stratejisi.
- Memory search/RAG, retention, redaction ve consumer-project privacy.
- Multi-tenant isolation, concurrency/lease ve disaster recovery.
- Schema registry, version negotiation ve migration policy.

Teknoloji seçiminin ertelenmesi doğrulanmamış stack bağımlılığını CORE'a sabitlememek için bilinçli sınırdır.
