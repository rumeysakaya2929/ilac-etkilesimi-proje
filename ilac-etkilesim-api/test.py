import pandas as pd
from main import gemini_ile_coklu_analiz_et, collection
import time

def test_sistemini_calistir():
    # 1. Veriyi yükle (Temizlenmiş verimiz)
    df = pd.read_csv("veri_seti_temiz.csv")
    test_veri = df.head(20) # 20'lik test kümesi
    
    skorlar = []
    
    print("🚀 Performans ve Hata Yönetimi Testi Başlatıldı...")

    for i, row in test_veri.iterrows():
        ilac1, ilac2 = row['birinci_ilac'], row['ikinci_ilac']
        print(f"Analiz: {ilac1} + {ilac2} ({i+1}/20)")
        
        try:
            # 2. ChromaDB sorgusu (RAG altyapısı)
            results = collection.query(query_texts=[f"{ilac1} ve {ilac2}"], n_results=2)
            context = results.get('documents', [[]])[0] or []
            
            # 3. Gemini Analizi
            cevap = gemini_ile_coklu_analiz_et([ilac1, ilac2], context)
            
            # 4. Basit Skorlama Mantığı
            if "🔴" in cevap or "TEHLİKELİ" in cevap or "İlişkili" in cevap:
                skorlar.append(1)
            else:
                skorlar.append(0)
                
        except Exception as e:
            # GÖRSELİNDEKİ O HATA MESAJINI YÖNETEN KISIM
            print("⚠️ Tüm anahtarlar tükendi veya başka bir hata oluştu.")
            skorlar.append(0)
        
        time.sleep(1) # API hız limitine takılmamak için bekleme

    # 5. Doğruluk Oranı Hesaplama
    dogruluk = (sum(skorlar) / len(test_veri)) * 100
    print(f"\n✅ Test bitti! Genel Doğruluk Oranı: %{dogruluk:.2f}")

if __name__ == "__main__":
    test_sistemini_calistir()