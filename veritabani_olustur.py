import pandas as pd
import chromadb
from chromadb.utils import embedding_functions
import os
import logging
from tqdm import tqdm

# ============================================================================
# LOGGING KONFIGÜRASYONU
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# MAIN PROCESS
# ============================================================================

file_name = 'veri_seti.csv'

if not os.path.exists(file_name):
    logger.error(f"❌ '{file_name}' dosyası bulunamadı!")
    exit(1)

logger.info(f"📂 {file_name} yükleniyor...")

# CSV okuma (sep= satırını atla)
df = pd.read_csv(file_name, skiprows=1, sep=',')
df.columns = df.columns.str.strip()

logger.info(f"✅ {len(df)} kayıt yüklendi")
logger.info(f"📊 Kolonlar: {df.columns.tolist()}")

# Veri temizliği
logger.info("🧹 Veri temizliği yapılıyor...")
df = df.dropna(subset=['birinci_ilac', 'ikinci_ilac', 'etkilesim_detayi'])
df['birinci_ilac'] = df['birinci_ilac'].str.strip()
df['ikinci_ilac'] = df['ikinci_ilac'].str.strip()
df['etkilesim_detayi'] = df['etkilesim_detayi'].str.strip()
logger.info(f"✅ Temizleme sonrası: {len(df)} kayıt")

# ChromaDB istemcisini ayarla
logger.info("🔌 ChromaDB bağlantısı kuruluyor...")
chroma_client = chromadb.PersistentClient(path="./vektor_deposu")
default_ef = embedding_functions.DefaultEmbeddingFunction()

# Eski koleksiyonu sil ve yenisini oluştur
try:
    chroma_client.delete_collection(name="ilac_etkilesimleri")
    logger.info("🗑️  Eski koleksiyon silindi")
except:
    pass

collection = chroma_client.get_or_create_collection(
    name="ilac_etkilesimleri",
    embedding_function=default_ef
)

logger.info("✅ Yeni koleksiyon oluşturuldu")

# Verileri batch halinde ekle
batch_size = 3000
logger.info(f"📥 Veri yüklemesi başlıyor (batch size: {batch_size})...")

with tqdm(total=len(df), desc="Veri yüklenme") as pbar:
    for i in range(0, len(df), batch_size):
        batch_df = df.iloc[i : i + batch_size]
        
        ids = [str(idx) for idx in batch_df.index]
        # İlaç isimlerini ve etkileşimi tek bir cümlede birleştirip yapay zekaya veriyoruz
        documents = (batch_df['birinci_ilac'].astype(str) + " ve " + 
             batch_df['ikinci_ilac'].astype(str) + " etkileşimi: " + 
             batch_df['etkilesim_detayi'].astype(str)).tolist()
        metadatas = [
            {
                "birinci_ilac": str(row['birinci_ilac']),
                "ikinci_ilac": str(row['ikinci_ilac'])
            }
            for _, row in batch_df.iterrows()
        ]
        
        try:
            collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            pbar.update(len(batch_df))
        except Exception as e:
            logger.error(f"❌ Batch {i} hatası: {e}")

logger.info(f"✅ Başarılı! Toplam {collection.count()} kayıt vektör deposunda")
logger.info("🎉 Sistem hazır!")