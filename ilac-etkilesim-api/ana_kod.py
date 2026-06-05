import os
import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Ayarlar ve API Yapılandırması
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash-lite')

# 2. Vektör Veritabanına Bağlan (CSV okumuyoruz!)
chroma_client = chromadb.PersistentClient(path="./vektor_deposu")
default_ef = embedding_functions.DefaultEmbeddingFunction()
collection = chroma_client.get_collection(name="ilac_etkilesimleri", embedding_function=default_ef)

def ilac_sorgula(ilac1, ilac2):
    # Kullanıcının aradığı ilaçları birleştirip vektör uzayında arıyoruz
    sorgu_metni = f"{ilac1} ve {ilac2}"
    
    # En yakın 3 sonucu getir (191 bin veri içinden anında bulur)
    results = collection.query(
        query_texts=[sorgu_metni],
        n_results=5
    )
    
    return results['documents'][0]

def gemini_ile_analiz_et(ilac1, ilac2, etkilesim_verileri):
    context = "\n".join(etkilesim_verileri)
    prompt = f"""
    Aşağıdaki ilaçlar ve bu ilaçlara ait veritabanı etkileşim bilgileri verilmiştir:
    İlaç 1: {ilac1}
    İlaç 2: {ilac2}
    
    Veritabanı Kayıtları:
    {context}
    
    Lütfen bu iki ilacın etkileşimi hakkında kullanıcıya profesyonel, anlaşılır ve uyarıcı bir özet sun. 
    Eğer veritabanında ciddi bir risk görülüyorsa bunu vurgula.
    """
    
    response = model.generate_content(prompt)
    return response.text

# 3. Uygulama Döngüsü
print("--- Akıllı İlaç Etkileşim Sistemi Hazır ---")
while True:
    i1 = input("\nBirinci ilacı girin (Çıkış için 'q'): ")
    if i1.lower() == 'q': break
    i2 = input("İkinci ilacı girin: ")
    
    print("Veritabanında 191 bin kayıt taranıyor...")
    bulunan_veriler = ilac_sorgula(i1, i2)
    
    print("Gemini analiz ediyor...")
    analiz = gemini_ile_analiz_et(i1, i2, bulunan_veriler)
    
    print("\n--- ANALİZ SONUCU ---")
    print(analiz)