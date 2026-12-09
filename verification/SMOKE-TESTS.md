# MO CHEN — Smoke Testleri

Aşağıdakiler kabul senaryolarıdır. Senaryo metni tek başına testin çalıştırıldığı anlamına gelmez.

## Sözleşme
1. Geçerli test-summary kabul edilir.
2. discovered sayısı sonuç kategorileriyle uyuşmazsa reddedilir.
3. success iken failed/flaky/interrupted/expectedFailures varsa reddedilir.
4. required check başarılı değilse success reddedilir.
5. didNotRun interrupted değerini aşarsa reddedilir.
6. Geçerli bağımsız PR audit kabul edilir.
7. Denetçi katkıda bulunduğu halde independent=true/GEÇTİ yazarsa reddedilir.
8. Merge-blocking bulgu varken GEÇTİ reddedilir.
9. PR audit Base/HEAD/Tested SHA eksikse reddedilir.
10. PR audit targetSha HEAD ile eşleşmiyorsa reddedilir.
11. Tested SHA HEAD değilse gerçek iki parent Base ve HEAD değilse reddedilir.
12. Test-summary parent listesi gerçek Git commit nesnesiyle eşleşmiyorsa CI düşer.
13. Skip, Base SHA'daki süresi dolmamış allowlist girdisi ve aynı gerekçe yoksa CI düşer.

## Depo
10. Zorunlu dosya eksikse yapı kontrolü başarısız.
11. Kırık Markdown yerel bağlantısı başarısız.
12. Python derleme hatası CI'ı düşürür.
13. Unit test hatası CI'ı düşürür.
14. CI kendi gerçek test sonuçlarından test-summary.json üretir; elle yazılmış fixture bu şartı karşılamaz.
15. `checks: []`, tüm kontrolleri `not_applicable` olan GEÇTİ ve failure kanıtsız `outcome: failure` reddedilir.
16. CI workflow, dependency manifest, test config veya verify script değişikliğinde K2 doğrudan diff denetimi yapılır.
17. CI gate summary outcome, event payload Base/HEAD, GITHUB_SHA, gerçek commit parent'ları ve Base-SHA skip policy değerlerini karşılaştırır.

## GitHub/pilot (insan/API doğrulaması gerekir)
18. PR CI yalnız read izinleriyle çalışır.
19. Workflow'da sır veya write token yoktur.
20. Üçüncü taraf action tam SHA ile pinlidir.
21. Main'e doğrudan push Ruleset/branch protection ile engellenmiştir.
22. quality-gate required check'tir.
23. CI yeşil olsa da bağımsız AUDIT ve PATRON merge kararı olmadan PR birleşmez.
24. PR HEAD değişince eski audit/CI kanıtı geçersizdir.
25. Açık PATRON izni olmadan canlı deploy/migration yapılmaz.

Her senaryo PASS/FAIL/NOT_RUN, commit/PR ve kanıt bağlantısıyla kaydedilir.
