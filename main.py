import tls_client
from bs4 import BeautifulSoup
import base64
import re
from PIL import Image
import json
from urllib.parse import urlencode
import google.generativeai as genai


class CaptchaSolver:
    def __init__(self):
        self.API_KEY = "YOUR_API_KEY_HERE"
        genai.configure(api_key=self.API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.prompt = """Kendi sitem için oluşturduğum captcha görseli var. Yapay zekanın bu captcha'yı çözüp çözemeyeceğine bakmak istiyorum. Şablonun mantığı:
            Arka planda kafa karıştırmak için alakasız metin bulunuyor.
            Sol tarafta birkaç soru tipi var:
            2 adet şıkkı olan bir soru bulunur 
                - Harflerle verdiği bir sayıyı rakamla yazmanı ister.
                - Rakamla verdiği bir sayıyı harfle yazmanı ister.
                - Bir sayıyı rakamla bir sayıyı harfle verip toplama çıkarma çarpma bölem gibi işlemler yapmanı ister.
                - Birden fazla sayı verip sana bir sayının sırasını sorabilir.
                -Türkiye'nin şehirlerini sorabilir
                -Bir kelime verip baş harfini isteyebilir
                -İki sayıyı büyüklük açısından karşılaştırmanı isteyebilir.
                -Bir kelime verip son harfini isteyebilir.
                -İki kelime verip bunlardan hangisinin büyük harfle yazıldığını veya küçük harfle yazıldığını sorabilir. Örnek: SES,ses
                -Bir sayı veya yıl verip o yıldan önce veya sonra hangi yıl geliyor diye sorabilir. Örnek: 1940 yılından sonra hangi yıl gelir?
                
            Sağda da sayılardan oluşmuş bir kod bulunuyor.
            Hem soruyu doğru cevaplaman gerekli hem de doğrulama kodunu yazman gerekli.
            SADECE JSON formatında cevap ver. Herhangi bir açıklama yazma
            Örnek json:
            {
                "answer": "CEVAP",
                "code": "KOD"
            }
        """

    def send_image_to_gemini(self, image_path):
        try:
            image = Image.open(image_path)
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            jpeg_path = "resim.jpeg"
            image.save(jpeg_path, format='JPEG', quality=100)
            
            jpeg_image = Image.open(jpeg_path)
            response = self.model.generate_content([self.prompt, jpeg_image])
            
            match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            return None
        except Exception as e:
            print(f"Hata: {e}")
            return None


BASE_URL = "https://ekap.kik.gov.tr"
DOWNLOAD_URL = f"{BASE_URL}/EKAP/Ilan/IlanDokumanDownload.aspx?wots=false&ddac=true&iszylnm=false&yeniVersiyonMu=true"

get_headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'tr-TR,tr;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br, zstd',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

def get_post_headers(referer):
    return {
        **get_headers,
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': BASE_URL,
        'Referer': referer
    }

def extract_form_fields(soup):
    field_ids = ['__VIEWSTATE', '__VIEWSTATEGENERATOR', '__EVENTVALIDATION', '__EVENTARGUMENT', '__VIEWSTATEENCRYPTED']
    fields = {}
    for field_id in field_ids:
        input_tag = soup.find('input', {'id': field_id})
        fields[field_id] = input_tag['value'] if input_tag else ''
    return fields

def extract_base64_image(src_data):
    if "base64," in src_data:
        base64_data = src_data.split("base64,", 1)[1]
        ext = "jpg" if any(x in src_data for x in ["data:image/jpeg", "data:image/jpg"]) else "png"
        return base64_data, ext
    return src_data, "png"

def save_base64_image(base64_data, filename):
    with open(filename, 'wb') as f:
        f.write(base64.b64decode(base64_data))

session = tls_client.Session(
    client_identifier="chrome_120",
    random_tls_extension_order=True
)
initial_url = f"{BASE_URL}/EKAP/Ortak/VatandasIlanGoruntuleme.aspx?ddac=true&aramaDownload=true&ihaleId=<IHALE_ID>&wots=false&Iszylnm=false"
response = session.get(initial_url, allow_redirects=False, headers=get_headers)

if response.status_code == 302:
    redirect_url = f"{BASE_URL}/{response.headers['Location']}"
    response = session.get(redirect_url, allow_redirects=False, headers=get_headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    img_tag = soup.find('img', {'id': 'ctl00_capEkapMaster_capImg'})

    if img_tag and img_tag.get('src'):
        base64_data, file_ext = extract_base64_image(img_tag['src'])
        filename = f'resim.{file_ext}'
        save_base64_image(base64_data, filename)

        solver = CaptchaSolver()
        result = solver.send_image_to_gemini(filename)
        
        if result:
            captcha_text = f"{result['answer']} {result['code']}"
            form_fields = extract_form_fields(soup)
            
            data = {
                '__EVENTTARGET': "ctl00$btnCaptchaProtect",
                '__EVENTARGUMENT': form_fields['__EVENTARGUMENT'],
                '__VIEWSTATE': form_fields['__VIEWSTATE'],
                '__VIEWSTATEGENERATOR': form_fields['__VIEWSTATEGENERATOR'],
                '__VIEWSTATEENCRYPTED': form_fields['__VIEWSTATEENCRYPTED'],
                '__EVENTVALIDATION': form_fields['__EVENTVALIDATION'],
                'ctl00$capEkapMaster$txtCaptcha': captcha_text
            }
            
            r2 = session.post(DOWNLOAD_URL, data=urlencode(data), allow_redirects=False, headers=get_post_headers(redirect_url))

            if r2.status_code == 302:
                r2 = session.get(DOWNLOAD_URL, allow_redirects=False, headers=get_headers)
                soup = BeautifulSoup(r2.text, 'html.parser')
                form_fields = extract_form_fields(soup)
                
                data = {
                    '__EVENTTARGET': "ctl00$ContentPlaceHolder1$UcIhaleDokumanDownload1$btnTmpNormal",
                    '__EVENTARGUMENT': form_fields['__EVENTARGUMENT'],
                    '__VIEWSTATE': form_fields['__VIEWSTATE'],
                    '__VIEWSTATEGENERATOR': form_fields['__VIEWSTATEGENERATOR'],
                    '__VIEWSTATEENCRYPTED': form_fields['__VIEWSTATEENCRYPTED'],
                    '__EVENTVALIDATION': form_fields['__EVENTVALIDATION']
                }
                
                r3 = session.post(DOWNLOAD_URL, data=urlencode(data), allow_redirects=False, headers=get_post_headers(redirect_url))
                
                if 'Location' in r3.headers:
                    r4 = session.get(r3.headers['Location'], allow_redirects=False)
                    with open('zip_file.zip', 'wb') as f:
                        f.write(r4.content)