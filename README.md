# 🧩 EKAP İhale Dökümanı İndirici

Bu proje, **EKAP (Elektronik Kamu Alımları Platformu)** üzerinde karşılaşılan captcha’ların yapay zeka ile çözülmesini ve ardından otomatik doküman indirme sürecinin yürütülmesini sağlar.  
Proje, **Google Gemini API**’sini kullanarak captcha’ları çözer ve `tls_client` aracılığıyla güvenli bir oturum yönetimi yapar.

---

## 🚀 Özellikler

- 🔐 **Captcha çözümü:** Görsel captcha’lar `Google Gemini` modeliyle çözülür.  
- 🌐 **Web etkileşimi:** `tls_client` kullanılarak tarayıcı benzeri HTTPS oturumları yönetilir.  
- 🧠 **Yapay zeka ile analiz:** Captcha içerisindeki karmaşık metin veya soru türleri doğal dil işleme modeliyle anlaşılır.  
- 📁 **Otomatik dosya indirme:** Doğru captcha çözümünden sonra gerekli doküman (örneğin ihale dosyası) otomatik olarak indirilir.  

---

## 🏗️ Proje Yapısı

### 🔸 `CaptchaSolver` Sınıfı

- **Görev:** Görsel captcha’yı yapay zeka modeliyle çözer.  
- **Metotlar:**
  - `send_image_to_gemini(image_path)`: Görseli alır, gerekli format dönüşümünü yapar ve Gemini API’ye gönderir. JSON formatında bir yanıt döner.

### 🔸 Yardımcı Fonksiyonlar

- `extract_form_fields(soup)`: HTML içerisindeki `__VIEWSTATE`, `__EVENTVALIDATION` gibi form alanlarını çıkarır.  
- `extract_base64_image(src_data)`: Base64 görsel verisini çözümler.  
- `save_base64_image(base64_data, filename)`: Görseli dosya olarak kaydeder.  
- `get_post_headers(referer)`: POST isteği için gerekli header bilgilerini oluşturur.

---

## ⚙️ Kullanılan Teknolojiler

| Kütüphane | Açıklama |
|------------|-----------|
| `tls_client` | Güvenli HTTPS oturumu sağlar (Chrome benzeri TLS profili ile) |
| `BeautifulSoup` | HTML ayrıştırma için kullanılır |
| `Pillow (PIL)` | Görsel işleme ve dönüştürme |
| `google-generativeai` | Gemini API entegrasyonu |
| `re`, `json`, `base64`, `urllib.parse` | Yardımcı standart Python kütüphaneleri |

---

## 🔑 Yapılandırma

Gemini API anahtarınızı `CaptchaSolver` sınıfı içerisindeki:
```python
self.API_KEY = "YOUR_API_KEY_HERE"
```
satırına eklemelisiniz.,

İndirmek istediğiniz ihale için ihale ID'sini, `main.py` dosyasında `initial_url` değişkenindeki `<IHALE_ID>` kısmına ekleyin.

---

## ▶️ Kullanım

1. Gerekli bağımlılıkları yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
2. `main.py` dosyasını çalıştırın:
   ```bash
   python main.py
   ```
3. Script, captcha görselini indirip çözecek ve ardından ilgili ihale dokümanını `zip_file.zip` olarak kaydedecektir.

---

## ⚠️ Uyarılar

- Bu proje yalnızca **araştırma ve test** amaçlıdır.  
- EKAP veya benzeri sistemlerde **yetkisiz erişim** veya **otomasyon** yasal sorumluluk doğurabilir.  
- Kullanıcı, kullanım amacının tüm sorumluluğunu taşır.

---

## 👨‍💻 Geliştirici

**Hüseyin Gencan**
