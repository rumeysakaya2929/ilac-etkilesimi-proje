import os
import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import logging
import itertools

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
    # Modelin yaratıcılığını (temperature) düşürerek daha kuralcı ve robotik yanıt vermesini sağlıyoruz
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

class Sorgu(BaseModel):
    ilac_listesi: list[str]

class AnalyzResponse(BaseModel):
    cevap: str
    durum: str

# ============================================================================
# RAG (YAPAY ZEKA) ÇOKLU ANALİZ FONKSİYONU
# ============================================================================
def gemini_ile_coklu_analiz_et(ilac_listesi: list, etkilesim_verileri: list) -> str:
    context = "\n".join(etkilesim_verileri) if etkilesim_verileri else ""
    ilaclar_metni = ", ".join(ilac_listesi)
    
    prompt = f"""
    Sen bir İlaç Etkileşim Denetim Sistemisin. Hastaya tavsiye vermiyor, GÜVENLİK ANALİZİ yapıyorsun.
    
    HASTAYIN İLAÇ LİSTESİ: {ilaclar_metni}
    İLGİLİ VERİTABANI KAYITLARI: {context}
    1. Analizi her durumda yap (Sistemde kayıt olmasa bile etken madde bazlı değerlendir).RED KURALI: Sadece ilaçlar tamamen uydurma ise (x, y gibi) veya veritabanı ile hiçbir ilgisi yoksa "Sistemde bulunmayan veya tanımsız ilaç girişi. Analiz reddedildi." yaz.

    2. İlaçların etken maddelerini karşılaştır (Parasetamol, NSAİİ, vb.).
    Risk varsa "🔴 TEHLİKELİ", yoksa "🟢 GÜVENLİ" başlığıyla sonuç ver.

    3. RİSK ANALİZİ: Parol ve Aspirin gibi ilaçların birlikte kullanımı mide riski taşıyorsa, bunu mutlaka '🔴 TEHLİKELİ' olarak işaretle.

    4. GÜVENLİK YASAĞI: Risk varsa "Güvenli" kelimesini kullanmak KESİNLİKLE YASAKTIR.

    5. GÜNLÜK PLAN: İlaçları şu düzende planla: "08:00 - {ilac_listesi[0]}, 20:00 - {ilac_listesi[1]}". Asla boş bırakma veya "Belirtilmedi" deme.
    
    6. İLGİSİZ VERİ YASAĞI: Sadece hastanın ilaçlarıyla ilgili bilgileri kullan. Veritabanından gelen alakasız başka ilaç isimlerinden ASLA bahsetme.

    ÇIKTI FORMATI:
    - Eğer red kararı verdiysen sadece "Sistemde bulunmayan veya tanımsız ilaç girişi. Analiz reddedildi." yaz.

    - Eğer veriler geçerliyse:
      - Durum Başlığı: (🟢 GÜVENLİ, 🟡 DİKKATLİ OLUN veya 🔴 TEHLİKELİ)
      
      - Analiz: Kısa ve keskin etkileşim açıklaması.

      - Günlük Plan: Saatli kullanım listesi.

      - Not: "Not: Bu ön bilgi amaçlıdır, lütfen klinik onay için uzman görüşü alınız."""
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
        ilaclar = [i.strip() for i in item.ilac_listesi if i.strip()]
        
        if len(ilaclar) < 2:
            return AnalyzResponse(cevap="Analiz yapabilmek için lütfen en az iki ilaç giriniz.", durum="hata")
            
        logger.info(f"📍 Çoklu Sorgu Alındı: {ilaclar}")
        
        bulunan_veriler = []
        
        if collection:
            for komb in itertools.combinations(ilaclar, 2):
                sorgu_metni = f"{komb[0]} ve {komb[1]}"
                results = collection.query(
                    query_texts=[sorgu_metni],
                    n_results=3
                )
                if results['documents']:
                    bulunan_veriler.extend(results['documents'][0])
                    
        analiz_sonucu = gemini_ile_coklu_analiz_et(ilaclar, bulunan_veriler)
        return AnalyzResponse(cevap=analiz_sonucu, durum="basarili")
        
    except Exception as e:
        logger.error(f"❌ Sorgulama hatası: {str(e)}")
        return AnalyzResponse(cevap=f"Bir hata oluştu: {str(e)}", durum="hata")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)