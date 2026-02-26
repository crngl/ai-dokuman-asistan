## AI İnternet Asistanı

Bu proje, masaüstünde çalışan basit bir **soru-cevap asistanıdır**.  
Sorulara **Wikipedia üzerinden** cevap arar ve sonuçları modern bir “soru sitesi” arayüzüne benzer bir tasarımla gösterir.

### Özellikler

- **Masaüstü uygulaması** (web tarayıcıya ihtiyaç yok, `tkinter` ile yazıldı).
- Türkçe veya İngilizce sorulara **Wikipedia tabanlı** kısa özetler döndürür.
- Üstte arama çubuğu ile serbest soru sorma.
- Renkli kategori butonları (Matematik, Bilim, Tarih, İş Dünyası, Teknoloji, Spor).
- Her kategori için **sık sorulan örnek sorular** listesi.
- Örnek sorunun yanındaki **`+` butonuna tıklayınca**, soru yerinde açılır/kapanır cevap görünümü.

### Kurulum

1. **Python 3.10+** kurulu olduğundan emin olun.
2. Proje klasörünü bir yere kopyalayın (örnek: `C:\Users\monster\ai-dokuman-asistan`).
3. Gerekli paketi yükleyin:

```bash
pip install requests
```

İstersen sanal ortam (venv) kullanabilirsin; zorunlu değil.

### Çalıştırma

- En kolayı: proje klasöründe yer alan **`run_ai_assistant.bat`** dosyasına çift tıkla.
- Alternatif olarak komut satırından:

```bash
cd C:\Users\monster\ai-dokuman-asistan
python gui_app.py
```

Uygulama açıldığında:

- Üst ortadaki arama kutusuna sorunu yazıp büyüteç butonuna bas.
- Ya da bir kategoriye (ör. **Bilim**) tıklayıp altındaki örnek sorulardan birinin yanındaki `+` butonuna basarak hızlıca cevap görebilirsin.

### Klasör Yapısı (Önemli Dosyalar)

- `gui_app.py` – Masaüstü arayüzü ve Wikipedia arama mantığı.
- `run_ai_assistant.bat` – Çift tıklamayla uygulamayı başlatan Windows betiği.
- `templates/` ve `app.py` – Eski web tabanlı sürüm (istersen ileride kullanabilirsin).

## 🔐 API Anahtarı (API Key)

Bu projenin şu anki sürümü **herhangi bir API anahtarı gerektirmez**.
Tüm cevaplar doğrudan Wikipedia üzerinden, ücretsiz olarak alınır.

İleride OpenAI veya başka bir LLM servisi entegre edersen,
buraya yeni API anahtarı talimatlarını ekleyebilirsin.

### Kişisel Bilgiler / Proje Sahibi


- **CEREN GÖL**:  
- **cerengol21@gmail.com**:  
- 

### Geliştirme Fikirleri

- Wikipedia dışındaki kaynaklara (ör. başka API’ler) destek eklemek.
- Cevapları daha kısa/uzun özetleyecek bir LLM (yapay zeka modeli) entegre etmek.
- Soru geçmişi kaydı ve “favori sorular” listesi eklemek.

