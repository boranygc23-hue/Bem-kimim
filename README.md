# Ben Kimim?

1930 sonrasının tanınmış kişilerini ipuçlarıyla anlatan kısa video serisi.
Çıktı: 4K dikey (2160×3840), 30 fps, 53 saniye, Türkçe metin + İngilizce altyazı, özgün müzik ve Türkçe seslendirme (`voice/`, `src/voice.py`).

    node src/render.cjs 01-rahibe-teresa            # output/ içine MP4 ve TR/EN SRT
    node src/render.cjs 01-rahibe-teresa --stills   # hızlı önizleme kareleri

- `episodes/*.json`: metinler, fotoğraflar (kaynak ve lisans), harita görünümleri
- `photos/`: kırpılmış arşiv fotoğrafları (`src/prep.py`) · `src/map/`: NASA uydu dokusu (`src/prep-map.py`)
- `src/globe.js`: gerçek koordinatlı küre ve güzergâhlar · `src/timeline.js`: süreler · `src/audio.py`: müzik

Kurallar: yalnızca gerçek görüntü, yalnızca kullanıma uygun lisans, cevaptan önce yüz ya da isim yok.
Birebir o olaya ait olmayan kareler altyazıda "temsilî" ya da "bugün" diye belirtilir.
Yayınlarken `output/<bölüm>.kaynaklar.txt` içeriği video açıklamasına eklenir (CC lisansları bunu ister).
CC BY-SA kareler içerdiği için videonun da CC BY-SA koşullarına uyması gerekebilir.

Gerekenler: Node + Playwright (Chromium), ffmpeg, Python + numpy.
Yazı tipleri: Anton ve Inter (SIL Open Font License).

Bilgi kaynakları: nobelprize.org (Teresa); planetary.org/space-missions/vostok-1 ve Wikipedia (Gagarin).
