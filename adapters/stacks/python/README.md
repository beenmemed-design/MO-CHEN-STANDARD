# Python — Stack Adaptörü

Bu belge `core/DEV.md` içindeki ortak doğrulama arayüzünü Python projelerine eşler. Proje araçları ve yapılandırması keşfedilmeden komut uydurulmaz.

## 1. Ortam ve bağımlılıklar
- Önce desteklenen Python sürüm aralığını `pyproject.toml`, `requires-python`, CI ve lock dosyalarından belirle.
- `uv.lock`, `poetry.lock`, `Pipfile.lock` veya requirements pinlerini esas al; lock dosyasını atlayarak CI'da serbest çözümleme yapma.
- Proje talimatında olmayan global paket kurulumları yapma. Mümkünse izole virtualenv kullan.

## 2. verify:* eşleme tablosu

| Standart kontrol | Gerçek komutun seçimi |
|---|---|
| verify:lint | Projede kurulu/pinli Ruff ise `ruff check .`; aksi durumda onaylı linter veya N/A. |
| verify:types | mypy/pyright yapılandırması ve script'i varsa onu çalıştır; yoksa N/A. |
| verify:unit | Mevcut pytest suite için `pytest`, unittest suite için `python -m unittest discover -s tests -v`. |
| verify:integration | Ayrı integration suite/marker varsa gerçek komutu; yoksa N/A. |
| verify:e2e | API/UI veya browser E2E altyapısı varsa gerçek runner; saf kütüphane/CLI projesinde gerekçeli N/A olabilir. |
| verify:security | Kilitli requirements/project bağımlılıkları üzerinde `pip-audit`; ayrıca secret scanning. |
| verify:all | Proje profiline uygun uygulanabilir kontrolleri sıralı çalıştıran tek belgeli komut. |

## 3. Yeni ve mevcut projeler
Yeni projede PLANCI, uygun test/lint/type araçlarını kapsam ve bakım maliyetine göre seçer. Mevcut projede DEV, önce mevcut CI ve bağımlılık dosyalarını okur; yalnızca MO CHEN adlarıyla eşleşsin diye pyproject/package komutları eklemez.

## 4. Test ve güvenlik bütünlüğü
- Pytest marker/config, `skip`, `xfail`, `filterwarnings` ve test keşif değişiklikleri K2 doğrudan diff incelemesine tabidir.
- Unittest `expectedFailure` ve pytest xfail testleri normal başarıya saklanmaz.
- Sıfır test veya tümü skip başarı değildir.
- Requirements/lockfile, pyproject build-system ve CI workflow değişiklikleri doğrudan incelenir.
- Secret içeren fixture/log/trace çıktıları commit edilmez.
