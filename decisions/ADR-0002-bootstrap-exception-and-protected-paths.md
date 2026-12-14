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
- decisions/**
- platforms/** içindeki rol/ajan yönergeleri
- verification/** içindeki zorunlu kalite ve kabul testleri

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
