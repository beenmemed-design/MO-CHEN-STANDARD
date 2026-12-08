# ADR-0001 — Sade MVP Çekirdeği

**Tarih:** 2026-12-08  
**Durum:** PATRON incelemesi bekliyor

## Bağlam
Önceki taslaklar belge, şema ve komut sayısını artırdı. Kaynaklar GitHub'a tam aktarılmadan ve pilot yapılmadan karmaşıklık artma riski doğdu. PATRON'un doğal dil kullanması gereklidir.

## Karar önerisi
1. Çekirdek beş belge: ANAYASA, PLANCI, DEV, AUDITOR, RELEASE-OPERATIONS.
2. AGENTS.md kısa giriş indeksidir.
3. İlk makine sözleşmeleri gerçek tüketicisi olan test-summary ve audit-report'tur.
4. PATRON doğal dil kullanır; zorunlu JSON/teknik form doldurmaz.
5. Üç iş modu: PLAN, DEV, AUDIT.
6. Teknoloji/platform ayrıntısı adaptörlere ayrılır.
7. Solo/multi-reviewer yönetişim profili, light/standard/high güvence profilinden ayrıdır.
8. Önce gerçek GitHub pilotu, sonra ihtiyaçla genişleme.
9. 2.1.2/v0.2 kaynakları kayıpsız arşivlenmeden yeni sürümle birleştirilmiş gibi sunulmaz.

## Sonuç
Olumlu: PATRON için düşük yük, daha az tekrar, kanıt akışına odaklanma.
Olumsuz: Görev/plan için otomatik JSON işleme ilk sürümde yok; her teknoloji adaptöründe komut eşlemesi gerekir.

İlk iki teknoloji pilotundan sonra belge, şema, komut, CI ve ajan görevleri yeniden değerlendirilir.
