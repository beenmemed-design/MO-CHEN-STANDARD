# GitHub Adaptörü

## Dal ve PR
- Main korumalı olmalı; ajanlar görev dalı ve PR kullanır.
- Zorunlu kalite kapısı geçmeden merge yapılmaz.
- Merge yetkisi PATRON'da kalır.
- Solo PATRON düzeninde bağımsız insan reviewer varmış gibi sahte onay kurulmaz. Required approval 0 ise bağımsız AUDIT ihtiyacı ortadan kalkmaz.

## Korumalı dosyalar — PATRON ön onayı zorunlu
Aşağıdaki alanlar standart güvenlik sınırıdır:
- core/**, contracts/**, tools/**, tests/**, pyproject.toml
- .github/workflows/**, .github/CODEOWNERS, .github/dependabot.yml, .github/pull_request_template.md
- AGENTS.md, adapters/github/**
- platforms/** içindeki rol/ajan yönergeleri
- verification/** içindeki zorunlu kalite ve kabul testleri

Bunlardan birini değiştiren her PR gerekçe, etki analizi, Base SHA diff incelemesi ve gerçek CI kanıtı sunar; PATRON'un açık ön onayı, katkı vermemiş bağımsız AUDITOR incelemesi ve PATRON merge kararı zorunludur. Bağımsız denetim yapılamazsa sonuç DOĞRULANAMADI kalır ve merge yapılmaz; istisna ancak ayrı, kapsamı açık PATRON kararıyla mümkündür. CODEOWNERS yalnız sahiplik metadatasıdır; Ruleset olmadan tek başına koruma uygulamaz.

## Ruleset / branch protection hedefi
PATRON, Settings içinden main için:
- Require a pull request before merging.
- Require status checks to pass; check adı quality-gate.
- Force push ve branch deletion engeli.
- DEV/AI ajanları bypass listesine eklememe.
- Solo modda bağımsız insan reviewer bulunmadığı için sahte required approval kurmama.
- Admin bypass yalnız belgelenmiş acil durum.
- Merge yöntemini sadeleştir; Squash önerilir.

Belge, ayarın gerçekten aktif olduğunu kanıtlamaz; ayar ekranı/API ayrıca doğrulanır.

## Actions güvenliği
- En düşük permissions.
- Üçüncü taraf Actions tam 40 karakter SHA ile sabitlenir.
- Checkout credentials kalıcı bırakılmaz.
- Gerekmiyorsa secrets aktarılmaz.
- Güvenilmeyen fork kodu pull_request_target ayrıcalıklı bağlamında çalıştırılmaz.
- PR workflow'u otomatik write/merge/release/deploy yapmaz.
- Workflow değişikliği korumalı dosya değişikliğidir.

## Olay ve revision eşlemesi
CORE, provider-neutral olay kategorileri kullanır. GitHub adaptörü gerçek olayları şöyle eşler:
- pull_request → change_request
- push → branch_update
- merge_group → merge_queue
- workflow_dispatch → manual

Base SHA, PR HEAD SHA ve CI Tested SHA farklı anlamdadır. pull_request olayında Base/HEAD payload'dan, Tested SHA gerçek workflow run'ından alınır. Tested SHA, HEAD ise doğrudan eşleşir; farklıysa gerçek Git commit nesnesinin tam iki ebeveyni Base ve HEAD olmalıdır. PR'ın JSON raporundaki parent listesi tek başına güvenilir kanıt değildir. push olayında PR Base/HEAD boş olabilir. merge_group için merge-queue test adayı ayrıca doğrulanır. workflow_dispatch tek başına PR kabul kanıtı değildir. github.sha her olayda PR HEAD değildir. PR HEAD değişirse eski CI/audit kanıtı geçersizdir. Skip istisnaları, `verification/SKIP-POLICY.json` dosyasının PR Base SHA sürümünden okunur; PR'da değiştirilen yeni allowlist kendi CI koşumuna yetki vermez.

Public okuma, dış AI araçlarına write/admin yetkisi vermez. Bu deponun CI'si yalnız standardın kendi dosyalarını doğrular; tüketici projelerin E2E/production kalitesini kanıtlamaz.


## Uygulama sınırı
- `patron_approval.py`, PATRON'un GitHub PR yorumundaki açık onayını GitHub API üzerinden doğrular.
- Genel sözleşme doğrulayıcısı (`tools/validate_contracts.py`) sağlayıcıya özgü HTTP başlıkları, yorum URL ayrıştırması veya GitHub kimlik uç noktaları içermez; adapter fonksiyonunu çağırır.
- İsteğe bağlı `GITHUB_TOKEN` yalnız okuma amaçlı GitHub API çağrısında kullanılır. Token yoksa public depo için anonim okuma denenir; API reddi doğrulama hatasıdır.
- Adapter testleri ağ taşıma katmanını mock eder; testler gerçek GitHub API üzerinde değişiklik yapmaz.

## Main push kanıtı ve Actions artifact

- Main push kanıtı PR HEAD veya PR sentetik merge SHA'sı değildir. Kaynak event workflow_run olmalı; Quality Gate workflow ID 445864732, event push, branch main, conclusion success ve event payload'ındaki iki repository ID aynı integer değer olmalıdır.
- Actions run kaydı, tam run_id + run_attempt endpoint'i ile yeniden okunur. Artifact içindeki run.runId ve run.attempt değerleri strict tip ve değer kontrolüyle doğrulanır; eski attempt artifact'ı yeni attempt yerine kullanılamaz.
- Salt okunur Actions API erişimi yalnız ayrı güvenilir verify-main-evidence job'ında actions: read ile yapılır. quality-gate.yml, PR scriptleri ve PR testleri bu token'ı almaz.
- Artifact metadata alanları digest ve expires_at doğrudan GitHub API yanıtından alınır. İndirilen ZIP baytlarının SHA-256 özeti resmi digest ile aynı olmalıdır.
- ZIP tam olarak tek test-summary.json girdisi içermelidir; compressed 64 KiB, uncompressed 256 KiB ve sıkıştırma oranı 20:1 sınırları uygulanır. Traversal, mutlak yol, symlink/özel dosya, duplicate ZIP adı ve duplicate JSON anahtarı reddedilir.
- Artifact durumları RUN_VERIFIED_ARTIFACT_VERIFIED, RUN_VERIFIED_ARTIFACT_EXPIRED ve DOĞRULANAMADI olarak ayrılır. Expired veya belirsiz artifact hiçbir zaman FRESH üretemez.
- FRESH, yalnız yerel ci_policy.py first-parent / --raw -z / tek atomik root STATUS.md kontrolü başarılı ve artifact durumu RUN_VERIFIED_ARTIFACT_VERIFIED olduğunda mümkündür.
- `verify-main-evidence`, önce tetikleyen `workflow_run` olayını tam run/attempt endpoint'leriyle doğrular; FRESH kararında ise STATUS'taki `verified_by_run_id`, `verified_run_attempt`, `verified_through_main_sha`, `verified_artifact_id`, `verified_artifact_sha256` ve `verified_artifact_expires_at` değerlerini Actions API'deki aynı run/attempt/artifact ile birebir eşleştirir.
- STATUS'taki artifact ID, `mo-chen-test-summary` adıyla; digest, API `sha256:` değeriyle; expiry ise API `expires_at` zaman damgasıyla eşleşmelidir. ZIP içindeki `run.runId` ve `run.attempt` da kayıtlı kimliklerle eşleşir.
- Artifact indirme URL'si yalnızca bu deponun tam `api.github.com/repos/.../actions/artifacts/{id}/zip` endpoint'i olabilir. İndirme yönlendirmesinde GitHub bearer token'ı hedef host'a aktarılmaz.
- `verified_through_main_sha` first-parent geçmişte bulunmalı ve ardından tam bir commit gelmelidir. Bu commit yalnız kök `STATUS.md` dosyasını normal dosya modunda değiştirebilir. Araya giren README/ROADMAP veya PR #11 dokümantasyon commit'i, boş commit, rename/copy, ekleme/silme, symlink ya da mode değişikliği kanıtı STALE yapar.
- Artifact expiry geçmiş ve API artifact'ın `expired` olduğunu doğrulamışsa (veya kayıtlı artifact ID artık erişilebilir değilse) durum EXPIRED olarak raporlanır; expiry öncesi erişilememe veya API tutarsızlığı DOĞRULANAMADI'dır. Her iki durumda da FRESH üretilmez.
