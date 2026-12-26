# MO CHEN STANDARD

**İnsan kontrolünde, kanıta dayalı yazılım mühendisliği yönetişim standardı.**

MO CHEN STANDARD; insanın doğal dilde verdiği yazılım hedeflerini, farklı teknoloji yığınlarında uygulanabilen kontrollü bir mühendislik sürecine dönüştürür. Amaç daha fazla belge veya otomasyon üretmek değil; gerekli kararları, gerçek test kanıtını ve insan onayını birbirinden ayırmaktır.

> **Durum:** `0.1.0-mvp-draft`. Bu depo tamamlanmış bir AI platformu veya production-ready ürün değildir. MVP standardı ve GitHub tabanlı bazı kontroller uygulanmıştır; gerçek tüketici projelerde iki pilot, kurulum/güncelleme/rollback kanıtı ve 1.0.0 kabulü henüz tamamlanmamıştır.

## Roller

| Rol | Sorumluluk |
|---|---|
| **PATRON** | İnsan sahibi; kapsamı, riski, kabulü ve nihai kararları belirler. |
| **PLANCI** | Gereksinim, kabul kriteri, mimari ve test planı üretir. |
| **DEV** | Onaylı kapsamı uygular, test eder ve PR sunar. |
| **AUDITOR** | Katkı vermediği değişikliği güvenilir Base SHA ve gerçek kanıtlarla salt okunur denetler. |

Bir oturum tek rol üstlenir. DEV kendi katkısına bağımsız AUDIT veremez. Merge, release ve deploy kararı PATRON'a aittir.

## Çalışma akışı

1. PATRON hedefi ve kapsamı belirler.
2. PLANCI gereksinim, kabul kriteri, risk ve doğrulama planını çıkarır.
3. Gerekli ön onaydan sonra DEV değişikliği ayrı dalda uygular ve PR açar.
4. CI, belirli bir commit üzerinde otomatik kontrolleri çalıştırır.
5. Bağımsız AUDITOR gerçek diff'i ve kanıtları Base SHA'daki kurallara göre inceler.
6. PATRON kabul ve merge kararını ayrı ayrı verir.
7. Release/deploy ve canlı doğrulama ayrı kabul kapılarıdır.

**Kanıtlar birbirinin yerine geçmez:** CI başarısı ≠ bağımsız AUDIT ≠ PATRON kabulü ≠ merge ≠ canlı doğrulama. PR HEAD değişirse eski HEAD'e ait CI ve AUDIT yeni değişikliği kapsamaz.

## Güvenilir kaynak ve güncel durum

- Bağlayıcı kurallar: güvenilir `main` veya hedef PR'ın Base SHA sürümündeki `AGENTS.md`, `core/` ve yürürlükteki ADR'ler.
- Canlı depo durumu: GitHub commit, PR, review, Actions ve Ruleset kayıtları.
- `STATUS.md`: yalnız `verified_through_main_sha` ile belirtilen commit'e ait tarihli snapshot; canlı durumun yerine geçmez.
- Açık PR, issue, sohbet özeti ve AI çıktısı tek başına kabul edilmiş karar veya kanıt değildir.
- Eksik kanıt başarı sayılmaz: sonuç `DOĞRULANAMADI` veya `ORTAM KISITI` olabilir.

## Depoda nereden başlanır?

- `AGENTS.md`: kısa giriş, oturum başlangıcı ve güvenlik sınırları.
- `core/ANAYASA.md`: bağlayıcı ilkeler ve yetki modeli.
- `core/PLANCI.md`, `core/DEV.md`, `core/AUDITOR.md`: rol kuralları.
- `core/RELEASE-OPERATIONS.md`: release, deploy, rollback ve işletim.
- `decisions/`: ADR karar kayıtları; dosyada yazan onay etiketi tek başına PATRON kararı değildir.
- `contracts/`, `tools/`, `adapters/`, `tests/`: makine sözleşmeleri, doğrulayıcılar, GitHub/stack adaptörleri ve testler.
- `platforms/`, `templates/`: platform yönergeleri ve proje başlangıç şablonu.
- `verification/`: pilot planı ve kabul/smoke testleri.
- `STATUS.md`, `ROADMAP.md`, `CHANGELOG.md`: tarihli durum, gelecek kabul kapıları ve değişiklik geçmişi.

Görev için tüm depoyu okumak gerekmez; önce bu giriş ve ilgili CORE/ADR okunur, sonra yalnız değişiklikle ilgili dosyalara inilir.

## Açık tamamlanma kapıları

1. **F-06:** PR tarafından değiştirilemeyen güvenilir politika kapısını canlı GitHub App, Environment, Ruleset ve negatif testle doğrulamak.
2. **F-AUDIT-03:** pip-audit runtime bağımlılıklarının hash doğrulamasını gerçek CI'da kanıtlamak.
3. **Kaynak kurtarma:** 2.1.2 ve v0.2 arşivlerini gerçek kaynaklardan alıp bütünlüklerini doğrulamak veya kapsam dışı bırakılmalarına karar vermek.
4. **Pilot 1 ve 2:** iki gerçek tüketici projede, farklı teknoloji yığınlarında kurulum ve uçtan uca akışı denemek.
5. **Release/operations:** sürümleme, update, rollback ve canlı doğrulamayı kanıtlamak.

Bu kapılar tamamlanmadan `1.0.0` veya production-ready iddiası yapılmaz. Ayrıntılı sıra ve kabul ölçütleri [ROADMAP.md](ROADMAP.md) içindedir.

---

**Temel ölçüt:** Bir kontrol ancak gerçek ortamda çalıştığı, ihlali yakaladığı ve sağladığı faydanın getirdiği süreç yükünden fazla olduğu gösterildiğinde tutulur.
