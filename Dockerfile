# 1. Resmi Python imajını kullanıyoruz (Bilgisayarındaki sürüme yakın)
FROM python:3.11-slim

# 2. Sunucu içinde projenin çalışacağı bir klasör oluşturup oraya geçiyoruz
WORKDIR /code

# 3. Bilgisayarımızdaki requirements.txt dosyasını sunucuya kopyalıyoruz
COPY ./requirements.txt /code/requirements.txt

# 4. Kütüphaneleri sunucuya yüklüyoruz
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# 5. Kalan tüm proje dosyalarını ve vektör veritabanını sunucuya kopyalıyoruz
COPY . .

# 6. Sunucunun dış dünyaya açacağı portu ve FastAPI'yi başlatma komutunu veriyoruz
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]