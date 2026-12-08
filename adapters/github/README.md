# GitHub Adaptörü

## Dal ve PR
- Main korumalı olmalı; ajanlar görev dalı ve PR kullanır.
- Zorunlu kalite kapısı geçmeden merge yapılmaz.
- Merge yetkisi PATRON'da kalır.
- Solo PATRON düzeninde bağımsız insan reviewer varmış gibi sahte onay kurulmaz. Required approval 0 ise bağımsız AUDIT ihtiyacı ortadan kalkmaz.

## Ruleset / branch protection hedefi
PATRON, Settings içinden main için:
- Require a pull request before merging.
- Require status checks to pass; check adı `quality-gate`.
- Force push ve branch deletion engeli.
- DEV/AI ajanları bypass listesine eklememe.
- Code owner review yalnız bağımsız CODEOWNER gerçekten mevcutsa.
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
CORE, provider-neutral olay kategorileri kullanır. Bu GitHub adaptörü gerçek GitHub event adlarını şöyle eşler:
- pull_request → change_request
- push → branch_update
- merge_group → merge_queue
- workflow_dispatch → manual

Base SHA, PR HEAD SHA ve CI Tested SHA farklı anlamdadır. pull_request olayında Base/HEAD payload'dan, Tested SHA gerçek workflow run'ından alınır. push olayında PR Base/HEAD boş olabilir. merge_group için merge-queue test adayı ayrıca doğrulanır. workflow_dispatch tek başına PR kabul kanıtı değildir. github.sha her olayda PR HEAD değildir. PR HEAD değişirse eski CI/audit kanıtı geçersizdir.

Public okuma, dış AI araçlarına write/admin yetkisi vermek anlamına gelmez. Bu deponun CI'si yalnız standardın kendi dosyalarını doğrular; tüketici projelerin E2E/production kalitesini kanıtlamaz.
