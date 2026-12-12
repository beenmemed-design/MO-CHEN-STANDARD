# Intelligence Plane — Makine Sözleşmeleri

Durum: schemaVersion 1 taslakları. Bunlar çalışan runtime veya production API bulunduğunu göstermez. Format: JSON Schema Draft 2020-12.

- task-envelope: görev niyeti, kapsam, kabul kriteri, revision, bağımlılık, risk ve bütçe.
- agent-assignment: ajan/rol/session/attempt/lease ataması; yetki vermez.
- agent-message: korelasyonlu ajan mesajı; yetki taşımaz.
- task-event: append-only görev yaşam döngüsü geçişi.
- agent-result: ajanın teslim iddiası, artifact ve kanıt referansları.
- memory-snapshot: SHA-pinned hafıza kaynak manifesti.
- memory-change-proposal: PR tabanlı hafıza değişiklik önerisi.

Capability grant, policy decision, PATRON approval proof ve execution receipt Intelligence sözleşmelerine konmaz; bunlar Trust & Control Plane'e aittir. Şema geçişi doğruluk/yetki kanıtı değildir. AgentMessage payload ve AgentResult iddiaları güvenilmeyen girdidir. MemoryChangeProposal PR/ADR ve PATRON kabulü olmadan kanonik hafızayı değiştiremez.

Pozitif/negatif fixture'lar contracts/examples/valid ve contracts/examples/invalid altındadır.

~~~bash
python tools/validate_contracts.py
python -m unittest discover -s tests -v
~~~
