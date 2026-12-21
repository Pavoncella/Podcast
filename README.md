# Echo Tygodnia

Podcast po polsku: w poniedziałki gry i rozrywka, we wtorki i piątki biznes i polityka, w czwartki technologie i AI.
Odcinki przygotowuje sztuczna inteligencja, głos jest syntetyczny (ElevenLabs).

- Strona: https://pavoncella.github.io/Podcast/
- Kanał RSS (do Spotify, Apple Podcasts, YouTube): https://pavoncella.github.io/Podcast/feed.xml

## Jak dodać odcinek

1. Scenariusz zapisz w `scenariusze/RRRR-MM-DD-temat.txt` ze znacznikami `[DŻINGIEL OTWIERAJĄCY]`, `[PRZEJŚCIE]`, `[DŻINGIEL ZAMYKAJĄCY]`.
2. Nagraj i zmiksuj: `narzedzia/build.sh <folder z scenariusz.txt> <voice_id> eleven_v4 0.4 0.3 <plik.mp3>`
   (klucz ElevenLabs w pliku `narzedzia/.elevenlabs_key`, który **nigdy** nie trafia do repozytorium).
3. Wrzuć MP3 do `odcinki/`, dopisz odcinek w `odcinki.json` (rozmiar w bajtach, długość w sekundach, źródła).
4. `python3 narzedzia/make_site.py` odświeża `feed.xml` i `index.html`.

Głos: Mateusz (`RDLrfjm9lUiYFiJCP29v`), model `eleven_v4`.
