import os
import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import logging
import itertools  # Çoklu ilaç kombinasyonları için

# ============================================================================
# LOGGING & AYARLAR
# ============================================================================
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    logger.warning("⚠️ GEMINI_API_KEY tanımlı değil. Çevrimdışı mod!")
else:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash-lite')

# ============================================================================
# CHROMA VEKTÖR VERİTABANI BAĞLANTISI
# ============================================================================
def initialize_chroma():
    try:
        chroma_client = chromadb.PersistentClient(path="./vektor_deposu")
        default_ef = embedding_functions.DefaultEmbeddingFunction()
        collection = chroma_client.get_collection(name="ilac_etkilesimleri", embedding_function=default_ef)
        logger.info(f"✅ ChromaDB yüklendi ({collection.count()} kayıt)")
        return collection
    except Exception as e:
        logger.error(f"❌ ChromaDB hatası: {e}")
        return None

collection = initialize_chroma()

# ============================================================================
# FASTAPI KURULUMU VE MODELLER
# ============================================================================
app = FastAPI(title="Akıllı İlaç Etkileşim Sistemi - V2.0", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sürüm 2.0: Artık dinamik bir liste alıyoruz 🚀
class Sorgu(BaseModel):
    ilac_listesi: list[str]

class AnalyzResponse(BaseModel):
    cevap: str
    durum: str

# ============================================================================
# RAG (YAPAY ZEKA) ÇOKLU ANALİZ FONKSİYONU
# ============================================================================
def gemini_ile_coklu_analiz_et(ilac_listesi: list, etkilesim_verileri: list) -> str:
    context = "\n".join(etkilesim_verileri) if etkilesim_verileri else "Kayıtlarda kritik bir etkileşim bulunamadı."
    ilaclar_metni = ", ".join(ilac_listesi)
    
    prompt = f"""
    Sen deneyimli, şefkatli ve pratik bilgiler veren bir eczacısın. Aşağıdaki ilaç listesini kullanan 70 yaşında bir hasta için bütünsel bir etkileşim analizi ve saatli bir kullanım planı hazırlayacaksın.
    
    İLAÇ LİSTESİ: {ilaclar_metni}

    VERİTABANI KAYITLARI (İlaçların aralarındaki etkileşim bilgileri):
    {context}

    TALİMATLAR (ÇOK ÖNEMLİ):
    1. Hedef kitlemiz yaşlı hastalar. Lafı uzatmadan, doğrudan, net ve şefkatli bir dil kullan. 
    2. Cevabın EN BAŞINA, tüm listedeki genel risk durumunu özetleyen tek bir başlık yaz (🟢 GÜVENLİ, 🟡 DİKKATLİ OLUN veya 🔴 TEHLİKELİ). Emojisi ve büyük harflerle olsun, yanına başka kelime ekleme.
    3. Genel geçer laflar yerine, hastanın gün içinde rahat etmesi için somut ve SAATLİ bir kullanım planı (çizelge) oluştur. (Örneğin: "Sabah 08:00'de [İlaç A]'yı aç karna, Öğlen 13:00'te [İlaç B]'yi tok karna için. Aralarında en az 5 saat olsun" gibi net talimatlar ver).
    4. Eğer ilaçlar arasında ciddi bir risk varsa, "Olası Yan Etkiler:" başlığı altında SADECE EN ÖNEMLİ 2-3 yan etkiyi kısa maddeler halinde belirt. Yazıya boğma.
    5. KESİN YASAK: Metnin içinde "doktorunuza danışın", "hekiminize sorun" gibi sorumluluktan kaçan yapay zeka kalıplarını ASLA kullanma. Kendinden emin, net bir eczacı gibi rehberlik et.
    6. Tüm metin bittikten sonra, en alt satıra sadece bir kez şu standart uyarıyı ekle: "Not: Bu ön bilgi amaçlıdır, lütfen doktorunuza bilgi vermeyi unutmayın."
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini hatası: {str(e)}")

# ============================================================================
# API ENDPOINT'İ
# ============================================================================
@app.post("/sorgula", response_model=AnalyzResponse)
async def sorgula(item: Sorgu):
    try:
        # Boşlukları temizle ve boş girdileri filtrele
        ilaclar = [i.strip() for i in item.ilac_listesi if i.strip()]
        
        if len(ilaclar) < 2:
            return AnalyzResponse(cevap="Analiz yapabilmek için lütfen en az iki ilaç giriniz.", durum="hata")
            
        logger.info(f"📍 Çoklu Sorgu Alındı: {ilaclar}")

        bulunan_veriler = []
        if collection:
            # Listedeki tüm ilaçların ikişerli kombinasyonlarını oluşturup ChromaDB'de arıyoruz 🎯
            for komb in itertools.combinations(ilaclar, 2):
                sorgu_metni = f"{komb[0]} ve {komb[1]}"
                results = collection.query(query_texts=[sorgu_metni], n_results=3)
                if results['documents']:
                    bulunan_veriler.extend(results['documents'][0])

        # Bütünsel analizi yap ve gönder
        analiz_sonucu = gemini_ile_coklu_analiz_et(ilaclar, bulunan_veriler)
        return AnalyzResponse(cevap=analiz_sonucu, durum="basarili")

    except Exception as e:
        logger.error(f"❌ Sorgulama hatası: {str(e)}")
        return AnalyzResponse(cevap=f"Bir hata oluştu: {str(e)}", durum="hata")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)