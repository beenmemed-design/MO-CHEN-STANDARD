# Node.js / JavaScript / TypeScript — Stack Adaptörü

Bu belge `core/DEV.md` içindeki standart doğrulama arayüzünü Node projelerinde nasıl yorumlayacağını açıklar. Komut adları ortak arayüzdür; projede bulunmayan npm script'leri varmış gibi çalıştırılmaz.

## 1. Önce paket yöneticisini ve mevcut araçları keşfet
- `package-lock.json` → npm; CI kurulumunda `npm ci`.
- `pnpm-lock.yaml` → pnpm; CI kurulumunda `pnpm install --frozen-lockfile`.
- `yarn.lock` → Yarn; Corepack ve uygun immutable/frozen install seçeneği.
- Kilit dosyası birden fazla veya hiç yoksa PLANCI'ya bildir; rastgele paket yöneticisi seçme.
- `package.json` scripts, tsconfig, test runner config, E2E runner config ve workflow'ları Base SHA'dan oku.

## 2. verify:* eşleme tablosu

| Standart kontrol | Gerçek komutun seçimi |
|---|---|
| verify:lint | package.json içinde tanımlı lint script'i; yoksa N/A. Proje kararı olmadan yeni script uydurma. |
| verify:types | TypeScript projesinde tanımlı typecheck script'i veya onaylı `tsc --noEmit`; JS-only projede N/A. |
| verify:unit | Yalnızca gerçek unit runner/suite. Playwright, Cypress veya başka E2E testlerini unit diye raporlama. |
| verify:integration | Mevcut integration/contract script'i; yoksa risk ve mimariye göre N/A. |
| verify:e2e | Projede kurulu ve yapılandırılmış gerçek E2E runner veya package script'i; ör. Playwright, Cypress ya da WebdriverIO. |
| verify:security | Kilitli bağımlılıklar için `npm audit`/eşdeğer package-manager denetimi ve secret scan. |
| verify:all | Yukarıdaki uygulanabilir kontrollerin belgelenmiş sıralı orkestrasyonu; ilk zorunlu hata non-zero döner. |

Gerçek script adı, komut satırı ve sürüm CI raporuna yazılır. N/A için gerekçe, risk etkisi ve PATRON kabulü kaydedilir.

## 3. Mevcut/yerleşik projeye giriş
Mevcut bir projeye girerken önce o projenin CI, test komutları ve yapılandırması incelenir. İlk görevde yeni lint/types/unit script'leri ekleyip kapsamı genişletme. Örneğin package.json yalnızca bir E2E runner komutu sağlıyorsa bu komut E2E olarak sınıflandırılır; bağımsız unit test yoksa unit N/A olarak raporlanır. PLANCI, proje risk profiline göre hangi minimum kalite açığının ayrı ve onaylı iş olarak kapatılacağını önerir.

## 4. Test bütünlüğü
- Kilit dosyası değişikliği güvenlik/tedarik zinciri diff incelemesi gerektirir.
- E2E runner'a ait `.only`, skip, test filtreleri ve config değişiklikleri K2 kapsamındadır.
- Sıfır test keşfi veya tümü skip başarı değildir.
- CI, Base/head/tested revision ve gerçek olay kategorisini raporlar.
- Sadece lint/build başarıları işlevsel testin yerine geçmez.
