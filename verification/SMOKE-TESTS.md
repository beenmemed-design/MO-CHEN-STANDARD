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

## Depo
10. Zorunlu dosya eksikse yapı kontrolü başarısız.
11. Kırık Markdown yerel bağlantısı başarısız.
12. Python derleme hatası CI'ı düşürür.
13. Unit test hatası CI'ı düşürür.
14. CI kendi gerçek test sonuçlarından test-summary.json üretir; elle yazılmış fixture bu şartı karşılamaz.
15. `checks: []`, tüm kontrolleri `not_applicable` olan GEÇTİ ve failure kanıtsız `outcome: failure` reddedilir.
16. CI workflow, dependency manifest, test config veya verify script değişikliğinde K2 doğrudan diff denetimi yapılır.

## GitHub/pilot (insan/API doğrulaması gerekir)
17. PR CI yalnız read izinleriyle çalışır.
18. Workflow'da sır veya write token yoktur.
19. Üçüncü taraf action tam SHA ile pinlidir.
20. Main'e doğrudan push Ruleset/branch protection ile engellenmiştir.
21. quality-gate required check'tir.
22. CI yeşil olsa da bağımsız AUDIT ve PATRON merge kararı olmadan PR birleşmez.
23. PR HEAD değişince eski audit/CI kanıtı geçersizdir.
24. Açık PATRON izni olmadan canlı deploy/migration yapılmaz.

Her senaryo PASS/FAIL/NOT_RUN, commit/PR ve kanıt bağlantısıyla kaydedilir.
