# ADR-0002 — İlk kuruluş PR'ı istisnası ve korumalı kalite kapısı

- **Durum:** PATRON ONAYLADI
- **Tarih:** 2026-12-08
- **Kapsam:** Yalnız PR #1
- **PR:** https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/1
- **Base SHA:** 0bd4dcba7643980f43a287a5a26430a1eaad3c42

## Karar 4-A — Bir defalık kuruluş denetimi

Base SHA'da core/AUDITOR.md ve bu standardın diğer yeni kuralları bulunmadığından, PR #1 için normal Base-SHA AUDITOR prosedürünün bütünüyle uygulanması mümkün değildir.

PATRON, yalnız bu ilk kuruluş PR'ı için şu sınırlarla istisna verir:
1. İnceleyici, Base SHA'da bulunmayan bir kuralı Base'de varmış gibi sunamaz.
2. İnceleme, PR'ın gerçek diff'i, güvenlik, yazılım mühendisliği, test bütünlüğü, sözleşmeler ve GitHub CI kanıtı üzerinden yapılır.
3. İnceleyici değişikliğe katkıda bulunduysa formal bağımsız AUDIT veremez; raporu danışmanlık/teknik gözlem olarak etiketlenir.
4. PR #1 sonucu kuruluş istisnası olarak ayrıca kaydedilir.
5. İstisna başka PR, sonraki commit veya gelecek sürümler için emsal değildir.

## Karar 5-A — Korumalı dosyalar

- core/**
- contracts/**
- tools/**
- tests/**
- pyproject.toml
- .github/workflows/**
- .github/CODEOWNERS
- .github/dependabot.yml
- .github/pull_request_template.md
- AGENTS.md
- adapters/github/**
- platforms/** içindeki rol/ajan yönergeleri
- verification/** içindeki zorunlu kalite ve kabul testleri
- decisions/**
- STATUS.md

Bu alanlardan birini değiştiren PR:
1. Değişiklik gerekçesini, riskini ve etkisini açıkça bildirir.
2. İlgili Base SHA dosyalarıyla satır satır karşılaştırılır.
3. Gerçek test/CI kanıtı üretir; yalnız doküman beyanı yeterli değildir.
4. PATRON'un açık ön onayını gerektirir.
5. Katkı vermemiş bağımsız AUDITOR tarafından incelenir. Denetim sağlanamazsa sonuç DOĞRULANAMADI kalır ve merge yapılmaz; istisna yalnız ayrı ve açık bir PATRON kararıyla tanımlanabilir.
6. PATRON'un açık merge kararı olmadan birleştirilmez.

CODEOWNERS tek başına teknik koruma sağlamaz. GitHub Ruleset/branch protection ayrıca etkinleştirilmeli ve doğrulanmalıdır. Bu kayıt ayarın etkin olduğuna dair kanıt değildir.

## Geçiş planı
- Şimdi: Koruma politikasını dokümante et; PR #1'i açık tut; merge yapma.
- PATRON GitHub ayarı: main için PR zorunluluğu, quality-gate required status check, force-push ve deletion engeli etkinleştir.
- Sonraki mimari adım: Güvenilir kalite kapısını PR'ın değiştirebildiği workflow/tool dosyalarından ayırarak ayrı, sabitlenmiş güven kaynağına taşı.


## PR #1 — Audit scope manifest bootstrap

Base SHA `0bd4dcba7643980f43a287a5a26430a1eaad3c42` does not contain an audit scope manifest. Under the one-time 4-A bootstrap exception, the next PR #1 AUDIT must use a separately PATRON-approved external manifest. The manifest stored in this PR is only a proposal until its exact SHA-256 digest is explicitly approved outside the PR branch. A digest copied from the report, PR branch, or manifest itself is not approval evidence. After this bootstrap, future PR audits must load the scope manifest directly from the trusted Base SHA.


## F-06 — Güvenilir politika kapısı (DEV tasarımı; PATRON kararı bekliyor)

### Güven sınırı

- Bu workflow yalnız varsayılan dalın (main) güvenilir sürümünden çalışır. PR HEAD checkout edilmez; PR artifact indirilmez ve PR kodu çalıştırılmaz.
- Tetikleyiciler: workflow_run (MO CHEN Standard Quality Gate, completed), issue_comment (created/edited/deleted) ve main dalı push.
- workflow_run kaynağı workflow_id 445864732 ve event=pull_request ile doğrulanır. Fork PR çözümlemesinde pull_requests[] alanına güvenilmez; head_sha, head_repository ve head_branch canlı açık PR API kaydıyla eşleştirilir.
- issue_comment filtresi yorumun asıl yazarı olan comment.user.id değerini depo sahibinin değişmez GitHub kullanıcı kimliğiyle karşılaştırır. Nihai onay kontrolü canlı yorum listesi, comment.user.id ve author_association=OWNER üzerinden yapılır.
- main push, main hedefli tüm açık PR'ları yeniden değerlendirir; böylece Base SHA ilerlediğinde eski Base SHA onayı geçerli kalmaz.

### Değişiklik kümesi ve PATRON ön onayı

- PR dosyaları GitHub REST API Link sayfalamasıyla okunur. 3.000 dosya sınırı aşılırsa, eksik sayfa varsa veya dönen dosya sayısı PR changed_files değeriyle uyuşmazsa kontrol başarısız olur.
- filename ve previous_filename birlikte denetlenir; korumalı alandan dışarı veya korumalı alana yeniden adlandırma korumayı atlayamaz.
- Koruma politikası PR'ın değiştiremediği Base SHA sürümündeki ADR-0002'den okunur. decisions/** bu F-06 tasarımıyla ayrıca korunur.
- PATRON yorumu repository, PR numarası, Base SHA, HEAD SHA, korumalı dosya sayısı, kanonik dosya kümesi SHA-256 özeti ve ONAYLANDI kararını içermelidir.
- Kod çitleri, blockquote ve HTML yorumu içindeki metinler onay olarak kabul edilmez. Değerlendirme sırasında PR snapshot'ı ve PATRON yorumları yeniden okunur; değişiklikte başarı verilmez.

### GitHub App ve token sınırları

- MO CHEN Trusted Policy Gate App yalnız MO-CHEN-STANDARD deposuna kurulur. Check Runs yazımı için runtime installation token yalnız Checks: Read & write kapsamındadır. Ruleset expected status-check source olarak App seçimi için App kurulumunda Commit statuses / statuses:write gerekip gerekmediği canlı UI/API ile doğrulanmadan kesin hükme bağlanmaz; diğer ilgisiz depo izinleri No access, webhook Inactive kalır.
- trusted-gate Environment yalnız main dalına izin verir. TRUSTED_GATE_APP_ID Environment variable; TRUSTED_GATE_APP_PRIVATE_KEY Environment secret olarak tutulur.
- GITHUB_TOKEN yalnız contents: read, pull-requests: read ve issues: read kullanır. Check Run yazımı ayrı App installation token ile yapılır; token tek repo ve checks: write izniyle daraltılır.
- App ID, Installation ID ve Ruleset integration_id farklı kimliklerdir. Ruleset beklenen kaynak alanında yalnız App integration_id seçilir.

### Check Run ve eşzamanlılık

- Required Check adı trusted-policy-gate olur. Check Run external_id depo ve HEAD SHA'ya deterministik bağlanır; varsa güncellenir, yoksa oluşturulur. Kontrol in_progress başlar ve her karar yolunda success veya failure ile tamamlanır.
- İşler PR bazında sıraya alınır; cancel-in-progress=false ve queue=max kullanılır. API hatası, eksik kanıt, belirsiz PR eşleşmesi veya stale SHA başarı üretemez.

### PATRON ön onay yorum şablonu

Bu yedi satırlık SHA/dosya özeti şablonu yalnızca MO-CHEN-STANDARD çekirdek deposunun kendi F-06 bootstrap kilidine özgü istisnadır. Pilot 1/2 veya başka tüketici projelere taşınmaz. Tüketici projelerde PATRON doğal dilde karar verir; gerekli SHA ve dosya kapsamı ankrajını PLANCI/DEV araçları üretir, doğrulama adaptörü gerçek OWNER kararını bu bağlama eşler. PATRON JSON, YAML veya kriptografik onay formu doldurmak zorunda bırakılamaz.

PATRON, yalnız bu çekirdek depo PR'ında PR Conversation alanına aşağıdaki şablonu güncel değerlerle yazar:

~~~text
**MO CHEN TRUSTED POLICY GATE APPROVAL**

- Repository: `beenmemed-design/MO-CHEN-STANDARD`
- Pull Request: #<PR_NUMBER>
- Base SHA: `<40-character-base-sha>`
- Target HEAD SHA: `<40-character-head-sha>`
- Protected File Count: `<count>`
- Protected File Set SHA-256: `<64-character-sha256>`
- Decision: ONAYLANDI
~~~

Bu onay yalnız tam eşleşen PR, Base SHA, HEAD SHA ve korumalı dosya kümesi için geçerlidir. PR açılması veya CI başarısı merge izni değildir. Bağımsız AUDIT ve ayrı PATRON merge kararı zorunludur.

### Bootstrap ve kabul

1. PATRON App'i yalnız bu depoya kurar; trusted-gate Environment variable ve secret değerlerini oluşturur.
2. F-06 PR'ı için PATRON tam SHA/dosya özeti bağlamlı ön onay verir; gerçek CI ve bağımsız AUDIT tamamlanır.
3. PATRON ayrı merge kararı verirse PR main'e alınır.
4. Main push ilk App Check Run'larını üretir. Ruleset'e trusted-policy-gate yalnız doğru App integration_id kaynağıyla eklenir.
5. Onaysız korumalı dosya değiştiren negatif test PR'ı failure üretmeli ve Ruleset merge'i engellemelidir.
6. Gerçek App, Environment, Ruleset kaynak kimliği ve negatif test doğrulanmadan F-06 canlı etkin kabul edilmez.

**Durum:** DEV uygulama önerisi; PATRON ön onayı, bağımsız AUDIT, canlı App kurulumu, Ruleset bağlama ve negatif test bekleniyor.

### STATUS kanıt koruması — P0

- Yalnız kök STATUS.md korumalı alana eklenmiştir; README, ROADMAP, CHANGELOG veya genel dokümantasyon bu ekleme nedeniyle korumalı değildir.
- STATUS.md değişikliklerinde filename ve previous_filename birlikte değerlendirilir; kök dosyayı başka yola taşıyarak korumadan çıkarmak mümkün değildir.
- Dokuz kanonik kanıt alanı tek commit'te atomik yazılır; PR #11 açıklayıcı STATUS metnini değiştirebilir ancak bu dokuz alanı içermez.
- App kurulum izni ile workflow runtime token izni ayrıdır. Runtime Check Run çağrısı yalnız checks:write kullanır; Ruleset kaynak seçimi için App installation statuses:write gereksinimi canlı test edilene kadar Commit statuses: No access kesin kabul sayılmaz.
