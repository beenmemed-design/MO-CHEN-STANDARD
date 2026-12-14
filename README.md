# MO CHEN STANDARD

**Bağımsız yazılım mühendisliği, geliştirme yönetişimi ve kanıt standardı.**

> **Durum:** 0.1.0-mvp-draft — PR #1 ve PR #3 birleşti; PR #3, 2026-12-14 tarihinde Squash & Merge edildi (merge commit `5b3676c5883f626cc30ef2b6061d043bf5fe3320`). Son tamamlanmış dokümantasyon CI snapshot'ı HEAD `8e6ec82269b9e2c5d3e30e244bd2b1cf342cae65`, [Run 49113578134](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49113578134) SUCCESS: 128/128 test, 41/41 Gitleaks, 10/10 required check. PATRON yorumu [#7668243006](https://github.com/beenmemed-design/MO-CHEN-STANDARD/pull/3#issuecomment-7668243006) yalnızca önceki HEAD `a404c1f...` için geçerlidir. PR #3'ün merge sonrası CI Run [49371279228](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions/runs/49371279228) SUCCESS'tir. Bu README tarihli kanıt snapshot'ıdır; canlı HEAD ve CI durumu için [main](https://github.com/beenmemed-design/MO-CHEN-STANDARD/tree/main) ve [Actions](https://github.com/beenmemed-design/MO-CHEN-STANDARD/actions) esas alınır. F-06, F-AUDIT-03, F-PR3-11, kaynak kurtarma ve iki pilot açıktır. Ayrıntı: [STATUS](STATUS.md), [ROADMAP](ROADMAP.md), [Issue #2](https://github.com/beenmemed-design/MO-CHEN-STANDARD/issues/2).  
> **Sürüm:** 0.1.0-mvp-draft

MO CHEN, insan proje sahibinin doğal dilde verdiği hedefleri gereksinime, mimari plana, doğrulanabilir koda ve kontrollü yayına dönüştüren projelerden bağımsız bir standarttır.

## Başlangıç
PATRON komut ezberlemek veya JSON doldurmak zorunda değildir. Normal Türkçe ile isteğini anlatır.

1. **PLAN:** Gereksinim, kabul kriteri, risk ve teknik plan.
2. **DEV:** Onaylı kapsam, test, kalite kontrolleri ve PR.
3. **AUDIT:** Bağımsız kanıt incelemesi.
4. **PATRON:** Nihai kabul, merge ve yayın kararı.
5. **RELEASE & OPERATIONS:** Yayın, canlı doğrulama, izleme ve rollback.

## Değişmez ilkeler
- İnsan PATRON nihai yetki sahibidir.
- Bir oturum yalnızca tek rol üstlenir.
- DEV kendi katkısını bağımsız denetleyemez.
- Makinece doğrulanabilen kontrol yazılı beyanla geçilmiş sayılamaz.
- Test, CI, denetim ve canlı doğrulama farklı kanıttır.
- Teknoloji araçları adaptörle seçilir; her projeye aynı stack dayatılmaz.
- Solo/multi-reviewer yönetişim profili, light/standard/high güvence profilinden ayrıdır.
- Public görünürlük, dış kişilere write/admin yetkisi vermez.

## Depo haritası
- `AGENTS.md`: Kısa ajan giriş kapısı.
- `ROADMAP.md`: PR #1 sonrası aşamalar ve 1.0.0 kabul kapıları.
- `core/`: Beş bağlayıcı belge.
- `contracts/`: Test özeti ve denetim raporu sözleşmeleri.
- `tools/`: Doğrulayıcılar.
- `adapters/github/`: GitHub olay, SHA, Actions ve branch koruma eşlemesi.
- `adapters/stacks/`: Node/TypeScript ve Python doğrulama komut adaptörleri.
- `platforms/`: ChatGPT, Google AI Studio Build ve Claude PATRON EDITOR yönergeleri.
- `templates/`: Proje/plan/PR şablonları.
- `verification/`: Pilot ve kabul testleri.
- `decisions/`: Mimari kararlar.
- `reviews/`: AI Studio, Claude ve bağımsız denetim raporları; formal AUDIT ile danışmanlık raporu ayrı tutulur.
- `source-2.1.2/`: Özgün 2.1.2 kaynak arşivi; tam kaynak yüklenene kadar yer tutucu.
- `draft-v0.2/`: Önceki v0.2 taslağı; tam ZIP içeriği yüklenene kadar yer tutucu.
- `.github/`: CI ve depo yapılandırması.

## Yerel doğrulama
Python 3.11+ desteklenir; CI uyumluluk matrisi Python 3.11 ve 3.14.10 sürümlerini sınar. Ruff sözdizimi tabanı `py311` olarak ayarlanmıştır. `contracts/requirements.txt` hash kilidi GitHub Actions Ubuntu 24.04 x86_64 hedefi içindir; diğer yerel platformlar aynı tam sürüm pinlerini içeren `contracts/requirements.in` girdisini kullanır.

Bu depo Python paketi olarak dağıtılmaz; `pyproject.toml` yalnızca Ruff araç yapılandırmasıdır. Bu nedenle sahte `[project]`/`requires-python` metadatası tanımlanmaz.

Python 3.11+:
~~~sh
python -m pip install -r contracts/requirements.in
python tools/verify_standard.py
python tools/validate_contracts.py
python -m unittest discover -s tests -v
~~~

Bu taslak 2.1.2'nin kayıpsız aktarımı veya v0.2'nin onaylanmış devamı değildir. Kaynak kurtarma durumu STATUS.md ve ROADMAP.md içinde izlenir. F-06 güven sınırı çözülmeden Pilot 1 başlatılmaz; iki gerçek pilot tamamlanmadan 1.0/üretime hazır iddiası yapılmaz.
