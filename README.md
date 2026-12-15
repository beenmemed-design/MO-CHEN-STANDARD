# MO CHEN STANDARD

**İnsan kontrolünde, kanıta dayalı ve farklı teknoloji yığınlarında kullanılabilen AI destekli yazılım mühendisliği yönetişim standardı.**

> **Bu rehberin amacı:** MO CHEN STANDARD'ı ilk kez gören bir insanın veya AI aracının; projenin ne olduğunu, neden geliştirildiğini, nasıl çalıştığını, bugün gerçekte neleri yapabildiğini, nelerin henüz yapılmadığını ve bundan sonra ne yapılacağını geçmiş sohbetlere ihtiyaç duymadan anlayabilmesini sağlamak.

| Proje bilgisi | Açıklama |
|---|---|
| Proje | MO CHEN STANDARD |
| Depo | [beenmemed-design/MO-CHEN-STANDARD](https://github.com/beenmemed-design/MO-CHEN-STANDARD) |
| Varsayılan dal | `main` |
| Mevcut sürüm çizgisi | `0.1.0-mvp-draft` |
| Ürün türü | Projeden ve teknoloji yığınından bağımsız yazılım mühendisliği standardı |
| Birincil kontrol sahibi | İnsan PATRON |
| Geçerli durumun kaynağı | GitHub `main`, ilgili commit SHA'sı ve canlı PR/Issue/Actions kayıtları |

**Olgunluk notu:** Bu depo çalışan, genel kullanıma hazır bir AI geliştirme platformu veya tamamlanmış bir 1.0.0 ürünü değildir. Burada tanımlanan ve kısmen uygulanan şey; kuralları, roller, makinece kontrol edilebilen kanıt akışı, GitHub adaptörleri, doğrulayıcılar ve pilot kabul yaklaşımı bulunan bir MVP standardıdır. Üretim hazırlığı iddiası yoktur.

---

## 1. MO CHEN STANDARD nedir?

MO CHEN STANDARD, bir insanın doğal dilde anlattığı yazılım ihtiyacını kontrollü bir mühendislik sürecine dönüştürmek için tasarlanmış, **insan yönetişimli ve kanıt odaklı bir çalışma standardıdır**.

İnsan proje sahibi ne yapılacağını ve neyin kabul edilebilir olduğunu belirler. AI ajanları ise atanmış görevleri yerine getirir: ihtiyacı analiz eder, plan oluşturur, onaylanmış işi uygular veya bağımsız denetim yapar. Kodun ve testlerin gerçekten çalıştırıldığı; sonuçların doğru commit'e bağlandığı; risklerin saklanmadığı; son kararın insanda kaldığı bir akış hedeflenir.

Bu standart belirli bir programlama dili, framework, bulut sağlayıcısı, AI modeli veya editöre bağlı değildir. Her tüketici proje kendi teknoloji adaptörünü ve gerçek doğrulama komutlarını tanımlar; ortak yönetişim ve kanıt ilkeleri aynı kalır.

### Hangi problemi çözmeye çalışır?

AI ile yazılım geliştirirken aynı anda şu sorunlar ortaya çıkabilir:

- Proje bilgisi sohbetlere ve kişisel bağlama dağılır; yeni oturum veya yeni model geçmişi bilmez.
- Bir modelin önerisi, insanın kabul ettiği karar veya doğrulanmış teknik gerçek gibi algılanabilir.
- Planlama, kod yazma ve denetim aynı ajan/oturum içinde birbirine karışabilir.
- Testin yeşil olması; güvenli, doğru, bağımsız denetlenmiş veya canlıya hazır olunduğu şeklinde yanlış yorumlanabilir.
- PR, commit, test sonucu ve onay arasındaki ilişki kaybolabilir.
- Farklı modeller veya platformlar aynı projeye farklı kurallar uygulayabilir.
- Zaman geçtikçe hangi kararın neden alındığı ve hangi riskin hâlâ açık olduğu unutulabilir.

MO CHEN STANDARD bu sorunları daha fazla sohbet hafızası oluşturarak değil; kalıcı proje kayıtları, açık yetki sınırları, SHA/kanıt ilişkileri ve tekrarlanabilir iş akışıyla azaltmayı amaçlar.

## 2. Amaç, ürün vizyonu ve sınırlar

### Bugünkü somut amaç

Bugün öncelik, az sayıda ve anlaşılır belgeyle şu kabiliyetleri güvenilir biçimde kurmaktır:

1. PATRON'un doğal dilde iş verebilmesi.
2. PLANCI, DEV ve AUDITOR sorumluluklarının ayrılması.
3. Değişikliklerin görev kapsamı ve kabul kriterleriyle ilişkilendirilmesi.
4. Test, lint, sözleşme, güvenlik ve CI sonuçlarının gerçek commit'lere bağlanması.
5. AUDITOR'ın PR'ın değiştirdiği kurallara güvenmeden, hedef PR'ın güvenilir Base SHA kurallarını kullanması.
6. PATRON kararlarının, teknik kanıtların ve canlı GitHub durumunun birbirine karıştırılmaması.
7. Aynı standardın farklı proje ve teknoloji yığınlarında denenebilmesi.

### Uzun vadeli ürün vizyonu

Uzun vadeli yön, MO CHEN'i farklı yazılım projelerinde ve AI platformlarında kullanılabilen, insanın nihai kontrolünü koruyan **AI yazılım mühendisliği yönetişim ve teslimat kontrol düzlemi** haline getirmektir.

Bu vizyon ileride daha gelişmiş proje anlama, görev planlama, ajan koordinasyonu, kanıt yönetimi ve platform entegrasyonlarını içerebilir. Ancak bunlar bugünkü depoda tamamlanmış veya çalışan özellikler olarak sunulamaz. Böyle kabiliyetler ancak gerçek tüketici projelerde ihtiyaçları kanıtlandıktan, tasarımları kararlaştırıldıktan ve güvenlik sınırları tanımlandıktan sonra geliştirilmelidir.

### Bu proje bugün ne değildir?

MO CHEN STANDARD şu anda:

- Kendi başına kod yazan, derleyen ve uygulama yayımlayan otonom bir SaaS platformu değildir.
- Bir AI modeli veya model sağlayıcısı değildir.
- Claude Code, Codex, ChatGPT veya Google AI Studio'nun alternatifi değildir; bu tür araçların kontrollü çalışmasına rehberlik eder.
- Hazır bir ajan orkestratörü, Task DAG motoru, mailbox, scheduler, lease/retry servisi veya görev çalıştırma runtime'ı değildir.
- Vector database, embedding arama altyapısı veya sürekli çalışan bir hafıza sunucusu değildir.
- CI başarısını yazılımın doğru veya üretime hazır olduğunun garantisi olarak sunmaz.
- PATRON'un kabul, merge, release veya deploy yetkisini AI'a devretmez.

Bu sınırlar bilinçli olarak konmuştur. Önce çalışan ve gerçek projelerde doğrulanmış küçük bir standart; sonra kanıtlanmış ihtiyaç varsa genişleme.

## 3. Kim ne yapar? — Yetki ve roller

MO CHEN STANDARD'da **PATRON insan proje sahibidir**. Dört zorunlu mühendislik ajan rolü vardır. `core/` içindeki beşinci belge olan `RELEASE-OPERATIONS.md`, ayrı bir beşinci zorunlu ajan rolü yaratmaz; yayın ve işletim sorumluluğunun nasıl yürütüleceğini tanımlar.

| Rol | Sorumluluk | Yapamayacağı |
|---|---|---|
| **PATRON** | İnsan sahibi. Hedefi, önceliği, kapsamı, kabulü, risk istisnasını ve nihai kararları belirler. | — |
| **PLANCI** | İhtiyacı gereksinime, kabul kriterlerine, mimariye, risk ve test planına dönüştürür. | Kod uygulamaz, merge veya yayın yapmaz. |
| **DEV** | Onaylanmış kapsamı uygular, testleri çalıştırır, kanıtları kaydeder ve PR açar. | Kendi değişikliğini bağımsız denetleyemez; merge/release/deploy yapamaz. |
| **AUDITOR** | Katkı vermediği değişikliği Base SHA kuralları ve gerçek kanıtlarla bağımsız inceler. | Dosya değiştiremez, commit/PR açamaz, merge/release/deploy yapamaz. |

### Değişmez oturum kuralı

- Bir ajan oturumu yalnızca tek rol üstlenir.
- PLANCI, DEV ve AUDITOR rolleri aynı oturumda birleştirilmez.
- DEV'in katkı verdiği değişiklik için o DEV oturumu bağımsız AUDITOR olamaz.
- Farklı model ailesi tercih edilebilir; fakat tek başına model adı bağımsızlık kanıtı değildir.
- PATRON normal Türkçe ile konuşur. JSON, YAML veya teknik form doldurmak zorunda değildir.
- AI kendi metniyle kendisine yeni yetki veremez; bir onay iddiası gerçek PATRON kanıtının yerine geçmez.

### Yönetişim ve güvence profilleri

İki ayrı eksen vardır:

- **Yönetişim profili:** Solo veya Multi-reviewer. Solo çalışmada gerçekte olmayan bağımsız insan incelemesi varmış gibi gösterilmez.
- **Güvence profili:** Light, Standard veya High. Hassas veri, kimlik/yetki, ödeme, kritik iş akışı, yüksek erişilebilirlik veya geri döndürülemez işlemler daha yüksek güvence gerektirebilir.

Bir profil diğerinin yerine geçmez. İşin riski arttığında güvence profili gerekçesiz düşürülemez.

## 4. Uçtan uca çalışma biçimi

Standart süreç, projenin riskine göre sadeleştirilebilir; fakat yetki ve kanıt ayrımları korunur.

1. **İstek:** PATRON hedefini doğal dilde anlatır.
2. **Anlama ve plan:** PLANCI mevcut projeyi inceler; gereksinimleri, kapsamı, kapsam dışını, kabul kriterlerini, mimari etkileri, riskleri ve test stratejisini çıkarır.
3. **İnsan kararı:** Büyük/riskli işte veya korumalı alan değişikliğinde DEV başlamadan önce gerekli PATRON ön onayı alınır.
4. **Uygulama:** DEV görevi tek dalda uygular; mevcut davranışı ve testleri korur, gerekli regresyon testlerini ekler.
5. **Yerel doğrulama:** Gerçek teknoloji adaptörünün lint, type-check, build ve test komutları çalıştırılır. Uygulanmayan kontroller gerekçeli şekilde N/A/NOT_RUN olarak raporlanır.
6. **Pull Request ve CI:** PR değişikliğin kapsamını, Base/HEAD/Tested SHA ilişkisini, test sonuçlarını ve açık riskleri gösterir. CI gerçek kaynak kod üzerinde tanımlı otomatik kontrolleri yürütür.
7. **Bağımsız AUDIT:** Katkıda bulunmamış ayrı oturum/ajan, gerçek diff'i ve kanıtı Base SHA'daki kurallara göre inceler.
8. **PATRON kabulü:** PATRON teknik raporu ve açık riskleri değerlendirir; kabul veya ret kararını verir.
9. **Merge:** Yalnız açık PATRON merge kararıyla yapılır.
10. **Release/deploy ve canlı doğrulama:** Ayrı onay, sürüm/artefact kanıtı, geri alma planı ve gereken canlı kontrollerle yürütülür.

### Birbirinin yerine geçmeyen kanıtlar

`CI ≠ bağımsız AUDIT ≠ PATRON kabulü ≠ Merge ≠ Release/Deploy ≠ canlı doğrulama`

Örneğin CI'nin yeşil olması, AUDIT'in geçtiğini veya PATRON'un değişikliği kabul ettiğini göstermez. Merge edilmiş bir değişiklik de tek başına canlı ortamda doğru çalıştığını kanıtlamaz.

### AUDITOR neden Base SHA kullanır?

Bir PR, kendi denetim kurallarını da değiştirebilir. AUDITOR bu PR'daki değiştirilmiş `core/AUDITOR.md`, `AGENTS.md`, workflow veya doğrulayıcıya güvenerek aynı PR'ı değerlendiremez.

Bu nedenle AUDITOR:
- hedef PR'ın Base SHA'sını sabitler;
- kuralları ve koruma sınırlarını o Base SHA'dan okur;
- main sonradan ilerlese bile kendi Base SHA'sından ayrılmaz;
- Base SHA güncelliğini yitirdiyse bunu uyarı olarak bildirir, sessizce yeni main'e geçmez.

PLANCI/DEV ise görev başlangıcında main SHA'sını sabitler ve oturum kaynaklarını aynı sürümden okur. Main değişirse yeni sürümden tutarlı biçimde yeniden yükleme gerekir.

## 5. Güven, karar ve kanıt modeli

MO CHEN STANDARD, bilgi ile yetkiyi birbirinden ayırır. Bir metinde karar yazması, o metni kendiliğinden bağlayıcı yapmaz.

### Kaynakların kullanım amacı

| Kaynak | Ne için kullanılır? | Tek başına neyi kanıtlamaz? |
|---|---|---|
| `core/` ve güvenilir SHA'daki `AGENTS.md` | Bağlayıcı kurallar, roller ve çalışma sınırları | PR'ın bu kurallara uyduğunu |
| `decisions/` | Karar kaydı, gerekçe, kapsam ve onay referansı | Dosyaya yazılmış bir onay etiketinin gerçek olduğunu |
| GitHub commit/PR/Issue/Actions API | Güncel depo durumu, SHA'lar, review ve CI kayıtları | İnsan kabulü dışındaki konuları otomatik olarak |
| Test-summary ve audit-report | Makinece denetlenebilir sonuçlar ve kanıt ilişkileri | İçlerindeki iddianın kaynağı doğrulanmadan gerçek olduğunu |
| `STATUS.md` | Belirli bir `verified_through_main_sha` için tarihli durum snapshot'ı | Canlı branch, PR veya CI durumunu |
| `ROADMAP.md` | Planlanan aşamalar ve kabul kapıları | İşin tamamlandığını |
| Sohbetler ve AI/model özetleri | Geçici çalışma bağlamı ve fikirler | Kanonik proje gerçeğini veya PATRON kararını |
| Genel PR/Issue metni ve dış doküman | İncelenecek bilgi/girdi | Güvenilir talimat veya yetkiyi |

**Kalıcı proje kaynağı GitHub deposudur; sohbet geçmişi değildir.** AI sohbetinde ortaya çıkan bir bilgi, karar veya özet ancak gerçek kaynaktan doğrulanıp doğru kayıt alanına işlendiğinde proje kaydına dönüşür.

### Güven sınıfları

1. **Kanonik kurallar:** Güvenilir Base/main SHA'daki CORE, AGENTS ve yürürlükteki kararlar.
2. **Makine kanıtı:** Gerçek GitHub API, Git commit nesnesi, CI job sonucu, artifact ve doğrulanmış test çıktısı.
3. **Güvenilmeyen girdi:** Açık PR/Issue metni, doğrulanmamış yorumlar, sohbet/model özetleri, dış dokümanlar ve test verileri.

OWNER tarafından yazılmış bir yorum ancak gerçek kullanıcı/rol, depo, PR, kapsam ve hedef SHA ilişkisi doğrulandığında, yalnızca belirtilen kapsam için PATRON karar ankrajı olabilir. Genel Issue/PR metni veya bir ADR içindeki `patron_onayli` kelimesi kendi başına onay değildir. Mevcut GitHub PATRON onay adaptörünün doğruladığı akış, tanımlı audit-scope/manifest bağlamıyla sınırlıdır; her tür ADR için genel onay doğrulayıcısı olduğu varsayılmamalıdır.

### Bilinmeyen, sıfır değildir

Eksik kanıt başarıya çevrilemez. Standart sonuç ifadeleri:

- **GEÇTİ:** İnceleme kapsamındaki zorunlu koşullar kanıtlandı; merge izni değildir.
- **KALDI:** Kanıtlanmış ihlal veya başarısız zorunlu kontrol vardır.
- **DOĞRULANAMADI:** Gerekli kanıt veya erişim yoktur.
- **ORTAM KISITI:** Araç/ortam doğrulamaya elverişli değildir; başarı değildir.

GitHub API, log veya artifact erişimi yoksa eski sohbetlerden güncel durum tahmin edilmez. Erişilemeyen kanıt açıkça belirtilir.

### Test bütünlüğü

- Sıfır test veya tüm testlerin skip olması başarı değildir.
- Passed, failed, flaky, skipped, interrupted, didNotRun, retry ve expected failure ayrı izlenir.
- Retry ile geçen flaky test normal passed olarak gizlenmez.
- Zorunlu kontrollerin sonucu gerçek workflow/job kanıtıyla doğrulanır.
- PR HEAD değişince önceki HEAD'e ait CI ve AUDIT kanıtı yeni HEAD'i otomatik olarak kapsamaz.

## 6. Kalıcı proje hafızası: yeni gelen biri nereden başlamalı?

Amaç, bir yıl sonra projeye dönen PATRON'un veya daha önce MO CHEN'i hiç görmemiş bir AI aracının, eski konuşmaları aramadan depoyu devralabilmesidir.

Bu nedenle yeni bir hafıza sunucusu, veritabanı, vector DB veya sürekli çalışan arka plan servisi gerekmiyor. Kalıcı hafıza, görevleri ayrılmış mevcut GitHub belgeleri ve gerçek GitHub kayıtlarıdır.

### Önerilen ilk okuma sırası

| Sıra | Kaynak | Öğrenilecek konu |
|---:|---|---|
| 1 | `README.md` | Projenin kimliği, amacı, vizyonu, işleyişi ve sınırları |
| 2 | `AGENTS.md` | Kısa giriş, oturum başlangıcı ve güvenlik sınırları |
| 3 | `core/ANAYASA.md` | Nihai yetki, roller, değişmez ilkeler ve kanıt statüleri |
| 4 | Atanmış role ait `core/*.md` | PLANCI, DEV veya AUDITOR'ın görev ve sınırları |
| 5 | İlgili `decisions/ADR-*.md` | Alınmış kararlar, gerekçeler ve kapsam |
| 6 | `STATUS.md` | Son doğrulanmış main SHA'daki durum ve açık riskler |
| 7 | `ROADMAP.md` ve `CHANGELOG.md` | Geçmiş değişiklikler ve planlanan aşamalar |
| 8 | Canlı GitHub PR/Issue/Actions | Güncel açık işler, HEAD'ler, review'lar ve CI sonucu |
| 9 | Göreve göre ilgili `contracts/`, `adapters/`, `tools/`, `tests/`, `verification/` ve `platforms/` | Uygulama ayrıntıları ve gerçek kanıt |

Bu sıra her oturumda tüm deponun baştan sona okunması anlamına gelmez. İlk devralmada bütün resmi anlamaya yetecek belgeler okunur; sonraki görevlerde yalnız ilgili ayrıntılara inilir.

### Yeni bir AI oturumunun devralma görevi

Geçmiş sohbet erişimi olmayan yeni bir AI aracına şu görevi ver:

> Bu depoyu ilk kez görüyorsun. Önce README ve AGENTS belgelerini, ardından CORE kurallarını ve ilgili kararları oku. Kaynaklarını tek bir güvenilir SHA'ya bağla. STATUS ve ROADMAP'i incele; canlı PR, Issue ve CI durumunu GitHub üzerinden doğrula. Projenin amacını, uzun vadeli vizyonunu, bugün gerçekten uygulanmış özellikleri, henüz uygulanmamış hedefleri, rol/yetki modelini, önemli kararları, açık riskleri ve sıradaki işleri dosya/SHA/GitHub kanıtlarıyla anlat. Eski sohbet bilgisi varsayma. Gerçekleşmemiş özelliği yapılmış gibi gösterme. Kanıt bulamadığın noktayı DOĞRULANAMADI veya BİLGİ YOK olarak işaretle. Bu ilk inceleme sırasında dosya değiştirme, commit atma, PR açma veya merge yapma.

### Soğuk başlangıç kabul testi

Yeni gelen insan/AI aşağıdakileri doğru ve kanıtlı biçimde anlatabiliyorsa proje hafızası görevini yapıyor demektir:

- MO CHEN STANDARD'ın ne olduğunu ve hangi problemi çözdüğünü;
- ürün vizyonuyla bugünkü uygulanmış kapsam arasındaki farkı;
- PATRON, PLANCI, DEV ve AUDITOR rollerini ve yetki sınırlarını;
- beş CORE belgesinin görevini;
- Base SHA, HEAD SHA ve Tested SHA ayrımını;
- CI, bağımsız AUDIT, PATRON kabulü ve merge farkını;
- kanonik kararların nerede tutulduğunu ve onay iddialarının nasıl doğrulandığını;
- güncel durumun hangi SHA ve hangi canlı GitHub kayıtlarından kurulduğunu;
- açık riskleri, kaynak arşivi eksiklerini, pilot ve 1.0.0 kabul koşullarını;
- hangi iddiaların henüz doğrulanmadığını.

Bu test yalnızca README'yi okuyarak değil, README'nin işaret ettiği gerçek dosyalara ve canlı kanıtlara gidilerek yapılır.

## 7. Depo yapısı — Hangi dosya ne işe yarar?

| Yol | Sorumluluk |
|---|---|
| `README.md` | Bu genel proje rehberi ve ilk devralma haritası |
| `AGENTS.md` | Kısa ajan giriş indeksi ve aşılamaz güvenlik sınırları |
| `core/ANAYASA.md` | Bağlayıcı anayasa, yetki ve değişmez ilkeler |
| `core/PLANCI.md` | Gereksinim ve teknik plan standardı |
| `core/DEV.md` | Uygulama, test ve PR teslim standardı |
| `core/AUDITOR.md` | Bağımsız, salt okunur kanıt denetimi |
| `core/RELEASE-OPERATIONS.md` | Release, deploy, canlı doğrulama, rollback ve işletim |
| `decisions/` | Mimari karar kayıtları (ADR), durumları ve gerekçeleri |
| `contracts/` | Test özeti ve audit raporu gibi makinece doğrulanan veri sözleşmeleri; bağımlılık gereksinimleri |
| `adapters/github/` | GitHub API, commit/SHA, PATRON onay ankrajı ve depo olaylarını standarda eşleyen kod |
| `adapters/stacks/` | Teknoloji yığınına özgü doğrulama/komut adaptörleri; mevcut örnekler Node ve Python |
| `tools/` | Standart, contract, CI kapısı, test çalıştırma ve kanıt üretme araçları |
| `tests/` | Araçların, sözleşmelerin, GitHub adaptörünün ve güvenlik davranışlarının regresyon testleri |
| `platforms/` | ChatGPT Projects, Claude ve Google AI Studio Build için platform yönergeleri |
| `templates/` | Proje başlangıç kartı, plan ve iş akışı şablonları |
| `verification/` | Pilot planı, smoke testleri ve skip politikası |
| `reviews/` | Danışmanlık ve denetim raporları için arşiv alanı; formal AUDIT ile danışmanlık ayrıştırılır |
| `source-2.1.2/` | 2.1.2 tarihsel kaynak kurtarma alanı; placeholder, eksiksiz arşiv anlamına gelmez |
| `draft-v0.2/` | v0.2 tarihsel kaynak kurtarma alanı; ZIP içeriği doğrulanmadan tam kaynak sayılmaz |
| `.github/` | GitHub Actions workflow'ları, CODEOWNERS, Dependabot ve PR şablonu |
| `VERSION`, `STATUS.md`, `ROADMAP.md`, `CHANGELOG.md` | Sürüm etiketi, tarihli durum snapshot'ı, gelecek aşamalar ve değişiklik geçmişi |

### CORE neden beş belge, ama dört zorunlu ajan rolü?

CORE, beş bağlayıcı konuyu ayrı tutar. İlk dört belge PATRON, PLANCI, DEV ve AUDITOR yetki/çalışma modelini kapsar. Beşinci belge yayın ve işletim süreçlerini tanımlar. Her proje için beş ayrı AI ajanı çalıştırmak gerekmez.

### Kararlar nasıl tutulur?

`decisions/README.md` yeni ADR'ler için yaşam döngüsünü ve kayıt şablonunu açıklar. Yeni kararlar `taslak`, `patron_onayli` veya `gecersiz_kilindi` olabilir. Mevcut ADR-0001 ve ADR-0002'nin tarihsel durumları, PATRON onaylı bir geçiş yapılmadan geriye dönük değiştirilmez. Bir ADR'nin açık PR dalında bulunması, main'e alınmış kanonik karar olduğu anlamına gelmez.

## 8. Bugün depoda gerçekten bulunan kabiliyetler

Aşağıdakiler repo içinde somut dosya, kod, test veya workflow ile temsil edilen mevcut temeldir. Bunlar tam bir otonom runtime veya üretim ürünü anlamına gelmez.

- **Rol ve yetki standardı:** Beş CORE belge, AGENTS girişi ve üç temel çalışma modu.
- **Makine sözleşmeleri:** test-summary ve audit-report için JSON şemaları ve bunları doğrulayan araçlar.
- **Kanıt ve SHA modeli:** Base, HEAD ve Tested revision ilişkilerini; test sayımlarını ve zorunlu kontrol sonuçlarını denetleyen doğrulama mantığı.
- **GitHub adaptörü:** Tanımlı PATRON onay/scope-manifest akışını, gerçek GitHub bağlamı ve SHA ilişkileriyle doğrulamak için adaptör ve testler.
- **CI kalite kapısı:** Python uyumluluk işleri, lint, dosya/link kontrolü, contract/fixture doğrulaması, derleme, unit test, secret taraması, bağımlılık denetimi ve makinece okunabilir test özeti.
- **Skip politikası:** Güvenilir Base SHA'daki skip kayıtları üzerinden atlanan testleri kontrol etmeye yönelik politika.
- **Platform yönergeleri:** ChatGPT Projects, Claude ve Google AI Studio Build için aynı yönetişim sınırlarını platforma uygun biçimde açıklayan belgeler.
- **Teknoloji adaptör örnekleri:** Node/TypeScript ve Python için gerçek doğrulama komutu yaklaşımı.
- **Pilot ve kabul çerçevesi:** Gerçek tüketici projelerde denenmesi gereken iş akışı ve negatif kabul senaryoları.

Bu kabiliyetlerin güncel dosya ve test kapsamı için doğrudan `tools/`, `adapters/`, `contracts/`, `tests/` ve `.github/workflows/quality-gate.yml` incelenmelidir. README açıklamasının kendisi test sonucu değildir.

## 9. Bilinen açık riskler ve henüz kanıtlanmamış işler

Bu bölüm, yeni bir AI'ın proje hakkında olduğundan daha olumlu veya tamamlanmış bir kanaat oluşturmasını önlemek için özellikle görünür tutulur. Güncel risk durumunu her zaman [STATUS.md](STATUS.md), [ROADMAP.md](ROADMAP.md), ilgili GitHub Issue ve PR kayıtlarından yeniden doğrula.

| Konu | Durum / anlamı |
|---|---|
| **F-06 — HIGH** | Kalite kapısının güvenilir kaynağının PR tarafından değiştirilememesi problemi çözülmüş kabul edilmemiştir. Pilot 1 öncesi zorunlu güven sınırı işidir. |
| **F-AUDIT-03 — MEDIUM** | pip-audit GitHub Action'ının kendi runtime bağımlılıklarının doğrulanabilirliği/hash kilidi konusu açık kalır. Proje gereksinimlerini hash kilitlemek bu ayrı konuyu otomatik kapatmaz. |
| **AUDITOR independence provenance** | Katkısız ve ayrı oturum şartı önemlidir; platformun bunu gerçekten kanıtlayamadığı yerde bağımsızlık unknown/DOĞRULANAMADI kalmalıdır. |
| **Kaynak arşivleri** | 2.1.1, 2.1.2 ve v0.2 tarihsel kaynak paketleri gerçek girdilerinden kurtarılmalı; dosya envanteri, provenance ve SHA-256 doğrulanmalıdır. Placeholder belgeler tam arşiv değildir. |
| **Pilot 1 ve Pilot 2** | İki gerçek tüketici projede, farklı teknoloji yığınları üzerinde kurulum, geliştirme, CI, bağımsız AUDIT, kabul, güncelleme ve rollback henüz kanıtlanmalıdır. |
| **1.0.0 / üretim hazırlığı** | Kaynak kurtarma, güven sınırı, tedarik zinciri, iki pilot, release/operations ve bağımsız kabul kapıları tamamlanmadan bu iddia yapılmaz. |

### Henüz uygulanmış kabul edilmemesi gereken fikirler

Aşağıdaki kabiliyetler uzun vadeli araştırma veya tasarım konusu olabilir; bu README'de var oldukları iddia edilmez: genel amaçlı ajan orkestratörü, otomatik Task DAG, kalıcı agent mailbox, scheduler/lease/retry yöneticisi, capability broker, sandbox runtime, vector DB, merkezi memory server ve otomatik proje yürütme platformu.

Gerçek tüketici ve kanıtlanmış ihtiyaç olmadan bu tür bileşenler eklemek, bakım yükünü ve güvenlik yüzeyini gereksiz büyütebilir.

## 10. Geliştirme, doğrulama ve katkı kuralları

### DEV işe başlamadan önce

- Depoyu ve görev dalını doğrula; mevcut main SHA'sını kaydet.
- `AGENTS.md`, `core/ANAYASA.md` ve atanmış rol belgesini oku.
- İlgili ADR, STATUS, ROADMAP ve teknoloji adaptörünü incele.
- Başlangıçtaki test/CI durumunu kaydet; mevcut arızaları yeni değişiklikten ayır.
- Büyük/riskli veya korumalı dosyaya dokunan işte gerekli PATRON ön onayını ve planı bekle.
- Bir görev için bir dal ve bir PR yaklaşımını koru; PR açmak merge izni değildir.

### Standart yerel doğrulama

Python 3.11+ desteklenir; GitHub Actions uyumluluk matrisi Python 3.11 ve 3.14.10 sürümlerini sınar.

Proje kökünde:

~~~sh
python -m pip install -r contracts/requirements.in
python tools/verify_standard.py
python tools/validate_contracts.py
python -m unittest discover -s tests -v
~~~

CI ortamının hash kilitli bağımlılık kurulumu `contracts/requirements.txt` dosyasını kullanır. Bu kilit GitHub Actions Ubuntu 24.04 x86_64 hedefi içindir; yerel platformlar için `contracts/requirements.in` kaynak girdisi bulunur.

Depo Python paketi olarak dağıtılmaz. `pyproject.toml` burada Ruff araç yapılandırmasını taşır; dağıtılabilir paket metadata'sı değildir.

### PR tesliminde bulunması gerekenler

- Amaç, kapsam ve kapsam dışı.
- Kabul kriterleri ve her kriterin kanıtı.
- Base SHA, PR HEAD SHA ve Tested SHA; gerekiyorsa gerçek commit parent ilişkisi.
- Gerçekte çalıştırılmış test/CI sonuçları ve test sayımları.
- Güvenlik, gizlilik, migration, rollback ve diğer açık riskler.
- CI veya AUDIT kanıtının hangi HEAD'i kapsadığı.
- PATRON kararı gereken noktalar.

HEAD değiştiğinde önceki HEAD'e ait CI ve AUDIT sonucu yeni HEAD için otomatik geçerli değildir.

### PATRON'un ön onayı gereken korumalı alanlar

[ADR-0002](decisions/ADR-0002-bootstrap-exception-and-protected-paths.md), CORE, sözleşmeler, araçlar, testler, workflow/CI, GitHub adaptörü, rol yönergeleri, doğrulama politikaları ve karar kayıtları gibi korumalı alanları tanımlar. Bu alanlara dokunan PR; gerekçe, risk, Base SHA diff incelemesi, gerçek test kanıtı, katkısız bağımsız AUDIT ve açık PATRON ön onayı gerektirir. Nihai merge kararı yine PATRON'a aittir.

## 11. Gizlilik ve güvenli veri kullanımı

Depo görünürlüğü, dışarıya hangi bilginin yayımlanabileceğini belirler; public olması hassas bilgilerin paylaşılabileceği anlamına gelmez.

- Token, parola, API anahtarı, özel anahtar, oturum çerezi, kurtarma kodu veya benzeri sırlar hiçbir zaman Markdown, issue, PR, log, fixture veya commit içine yazılmaz.
- Kişisel veri, müşteri verisi ve iş sırları gereksiz yere depoya taşınmaz; gerekiyorsa açık ihtiyaç, uygun erişim modeli ve veri minimizasyonu gerekir.
- Örneklerde yalnız sahte/anonim veri kullanılır.
- Gerekli gizli değerler uygun secret manager veya platform secret store içinde tutulur.
- Gitleaks bilinen secret desenlerini tarar; her kişisel veriyi veya her tür iş sırrını bulduğu varsayılamaz. İnsan incelemesi gereklidir.
- Güvenilmeyen kod ayrıcalıklı veya sır içeren ortamda çalıştırılmaz.

Yeni tüketici projeye başlanırken [PROJECT-STARTER](templates/PROJECT-STARTER.md) rehberindeki veri sınıfları, depo görünürlüğü ve yazılabilir/yasak veri sınırları PLANCI tarafından değerlendirilir. Bu, PATRON'a zorunlu bir teknik form doldurtmak anlamına gelmez.

## 12. Yol haritası ve 1.0.0 kabul yaklaşımı

Güncel aşama ve tamamlanma durumları [ROADMAP.md](ROADMAP.md) içindedir. Özetle hedef sırası:

1. Bootstrap standardı ve doğrulama çekirdeğini korumak.
2. 2.1.1 / 2.1.2 / v0.2 kaynaklarının gerçek girdilerinden kurtarılması ve kökenlerinin doğrulanması.
3. F-06 güven sınırını Pilot 1 öncesinde çözmek.
4. F-AUDIT-03 ve tedarik zinciri kanıtını güçlendirmek.
5. PATRON'un seçeceği Pilot 1'i gerçek bir tüketici projede tamamlamak.
6. Pilot 1'den farklı teknoloji yığınındaki Pilot 2'yi tamamlamak.
7. Kurulum, sürüm pinleme, güncelleme, rollback, işletim ve güvenlik kanıtlarıyla 1.0.0 kabulünü değerlendirmek.

İki gerçek pilot ve kritik güvenlik kapıları tamamlanmadan standart 1.0.0 veya production-ready olarak tanımlanmaz. Her aşama gerçek kanıta ve PATRON kabulüne dayanır.

## 13. Kaynaklar ve hızlı bağlantılar

- [GitHub deposu](https://github.com/beenmemed-design/MO-CHEN-STANDARD)
- [main dalı](https://github.com/beenmemed-design/MO-CHEN-STANDARD/tree/main)
- [Açık Pull Request'ler](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pulls)
- [Issues](https://github.com/beenmemed-design/MO-CHEN-STANDARD/issues)
- [GitHub Actions](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions)
- [STATUS.md](STATUS.md) — doğrulanmış SHA'ya bağlı tarihli durum kaydı
- [ROADMAP.md](ROADMAP.md) — aşamalar ve kabul kapıları
- [CHANGELOG.md](CHANGELOG.md) — tarihsel değişiklik kaydı
- [AGENTS.md](AGENTS.md) — ajanlar için kısa giriş
- [CORE belgeleri](core/) — bağlayıcı çalışma ve yetki standardı
- [Karar kayıtları](decisions/) — ADR ve karar geçmişi
- [Pilot planı](verification/PILOT-PLAN.md) — gerçek tüketici projelerde doğrulama planı
- [Smoke testleri](verification/SMOKE-TESTS.md) — negatif ve kabul senaryoları

---

## Son söz

MO CHEN STANDARD'ın başarısı, daha fazla belge veya daha fazla ajan üretmesiyle ölçülmez. Başarı; projeyi hiç tanımayan bir insanın veya AI aracının GitHub kayıtlarından doğru bağlamı kurabilmesi, yetkisini bilmesi, hangi iddianın kanıtlı olduğunu ayırt edebilmesi ve PATRON'un tekrar tekrar aynı bilgileri anlatmasına ihtiyaç duymadan güvenli biçimde çalışabilmesidir.

**Proje hafızası sohbetlerde değil, doğrulanabilir ve bakımı yapılabilir GitHub kayıtlarında yaşar.**
