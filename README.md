# M.Hadi AI — School Edition

Gəncə şəhər Məhəmməd Hadi adına 10 nömrəli tam orta məktəb üçün Flask + Groq əsaslı məktəb saytı və AI köməkçisi.

## Windows-da işə salmaq

1. ZIP-i çıxart.
2. `START-WINDOWS.bat` faylını iki dəfə kliklə.
3. İlk açılışda `.env` faylı yaranacaq və Notepad açılacaq.
4. `.env` faylında bu sətri öz Groq açarınla doldur:

   `GROQ_API_KEY=buraya_api_acarini_yaz`

5. Faylı yadda saxla və `START-WINDOWS.bat`-ı yenidən aç.
6. Sayt brauzerdə `http://127.0.0.1:5000` ünvanında açılacaq.

İlk işə salınmada Python kitabxanaları internet vasitəsilə quraşdırılır. Python 3.10 və ya daha yeni versiya lazımdır.

## Şəkillər və mənbələr

Saytda həmin məktəbə aid açıq yayımlanmış fotolar yerləşdirilib. Fotoşəkillər orijinal yayımlandığı mənbələrdən birbaşa yüklənir; buna görə şəkillərin görünməsi üçün internet bağlantısı lazımdır. Foto mənbələri səhifənin aşağı hissəsində linklərlə göstərilir:

- Gəncə şəhər M.Hadi adına 10 nömrəli məktəbin yeni binası — Gencexeber.az.
- Məktəbdə 12 may 2026-cı il tarixli müəllim görüşü və şagird layihələri — Azərbaycan müəllimi.
- Məktəbdə 17 aprel 2025-ci il tarixli görüş — Gəncə Şəhər İcra Hakimiyyəti.

Şəkillərin müəllifliyi və ilkin yayım mənbələri həmin nəşrlərə aiddir. Sayt fotoları lokal arxivə köçürmür, onların mənbə ünvanlarını göstərir.

## Groq modeli

Standart model `openai/gpt-oss-120b`-dir. Groq 16 avqust 2026-cı ildə `llama-3.3-70b-versatile` modelini pulsuz/developer planları üçün dayandırıb. Köhnə `.env` və ya Render parametrində həmin model qalıbsa, proqram onu avtomatik yeni modelə keçirir. Əgər hesabda 120B modelinə giriş yoxdursa, avtomatik `openai/gpt-oss-20b` modelini də sınayır. Model seçimini `.env` faylındakı `GROQ_MODEL=` sətrindən dəyişmək mümkündür.

## Render-də yayımlamaq

1. Layihəni GitHub-a yüklə. `.env` faylını GitHub-a qətiyyən yükləmə.
2. Render-də bu repozitoriya ilə yeni Web Service yarat.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Environment Variables bölməsində `GROQ_API_KEY` və istəsən `GROQ_MODEL` əlavə et.

Render-də pulsuz xidmət planı boş qalanda yuxuya gedə bilər; 24/7 fasiləsiz işləmə zəmanəti yoxdur.

## Layihə quruluşu

- `app.py` — Flask serveri və Groq bağlantısı
- `templates/index.html` — məktəbə uyğun ana səhifə, fotolar və çat
- `static/css/style.css` — akademik rəng palitrası, mobil görünüş və keçid animasiyaları
- `static/js/app.js` — chat, mobil menyu, foto qalereyası və lightbox
- `static/img/favicon.svg` — məktəbin 10 nömrəli nişanı
- `data/school.json` — məktəbin məlumat bazası
- `.env.example` — API açarı üçün nümunə fayl

## Məlumat qaydaları

- “Zavuc/müavin kimdir?” sualına: “Məktəbin müavinləri Günel və Ülviyyədir.”
- Direktor barədə cavab 17.05.2024 tarixli məlumatı tarix göstərməklə təqdim edir.
- Müəllimlərin ümumi sayı məlum olmadığı üçün rəqəm uydurulmur.

API açarını heç kimə göndərmə və `.env` faylını paylaşma.
