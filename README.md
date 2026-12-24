# Ben Kimim?

1930 sonrasının tanınmış kişilerini ipuçlarıyla anlatan kısa video serisi.
Çıktı: 4K dikey (2160×3840), 30 fps, 53 saniye, Türkçe metin + İngilizce altyazı, özgün müzik.

    node src/render.cjs 01-rahibe-teresa            # output/ içine MP4 ve TR/EN SRT
    node src/render.cjs 01-rahibe-teresa --stills   # hızlı önizleme kareleri

- `episodes/*.json`: bölüm metinleri, renkler, sahne adları
- `src/scenes.js`: çizimler · `src/timeline.js`: süreler · `src/audio.py`: müzik

Cevap ekranında fotoğraf için bölüm dosyasına eklenir (yalnızca lisansı uygun JPEG):
`"photo": {"file": "photos/ad.jpg", "credit": "Fotoğrafçı / Lisans"}`

Gerekenler: Node + Playwright (Chromium), ffmpeg, Python + numpy.
Yazı tipleri: Anton ve Inter (SIL Open Font License).

Bilgi kaynakları: nobelprize.org (Teresa); planetary.org/space-missions/vostok-1 ve Wikipedia (Gagarin).
