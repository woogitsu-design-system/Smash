# Decyzja techniczna — Godot

Rekomendacja: Godot 4.6+ (wybierz i przypnij sprawdzone stabilne wydanie), GDScript, renderer Mobile, Jolt Physics. Godot zapewnia pełne 3D i mobilny renderer, a Jolt jest wbudowany i domyślny w nowych projektach od 4.6. Unity 6 URP pozostaje rozsądną alternatywą, zwłaszcza gdy zespół ma doświadczenie i licencjonowane assety; nie jest automatycznie zbyt ciężki dla tej gry. Nie ma uczciwego porównania FPS ani wielkości APK bez dwóch porównywalnych buildów. Godot ma mniejszy ekosystem gotowych integracji reklamowych i zakupowych. Brak SDK reklamowego w MVP ogranicza znaczenie tego problemu.

Godot: Mobile dla współczesnych telefonów, Compatibility dla starszych po zweryfikowaniu wyglądu. Nie używać Forward+ dla Androida. Vulkan/Metal na urządzeniach wspieranych. Ustawienia grafiki niezależne od logiki, 60 tick/s fizyki, profilować na prawdziwym sprzęcie; wyższe tick rate dopiero jeśli testy wykażą potrzebę.

Dokumentacja zweryfikowana 28.11.2026:
- https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html
- https://docs.godotengine.org/en/4.6/tutorials/physics/using_jolt_physics.html
- https://docs.godotengine.org/en/stable/tutorials/physics/troubleshooting_physics_issues.html
- https://docs.unity.com/en-us/engine/6000.5/manual/analysis/graphics-performance-profiling/in-urp/understand-performance/understand-performance

Starter w paczce służy do walidacji fizyki. Nie jest dowodem wydajności ani zgodności z Androidem; środowisko generowania paczki nie miało Godota, nie uruchomiono projektu.
