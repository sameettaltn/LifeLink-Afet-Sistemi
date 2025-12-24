import sqlite3
import threading
import os
import qrcode
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from pyngrok import ngrok

# =================================================================
# DİKKAT: ALDIĞIN KODU AŞAĞIDAKİ TIRNAKLARIN İÇİNE YAPIŞTIR
# Örnek: ngrok.set_auth_token("2AxUz...5kL")

ngrok.set_auth_token("3713UzXfgnIOss6sxJzGDYWeDxK_7TtfmVRZbn4w7yZxPURwG")

# =================================================================

app = Flask(__name__)

# --- VERİTABANI KISMI ---
def veritabani_kur():
    baglanti = sqlite3.connect('ihbarlar.db', check_same_thread=False)
    imlec = baglanti.cursor()
    imlec.execute('CREATE TABLE IF NOT EXISTS cagrilanlar (lat REAL, lng REAL, zaman TEXT, tur TEXT)')
    baglanti.commit()
    baglanti.close()

veritabani_kur()

# --- WEB SİTESİ ROTALARI ---
@app.route('/')
def ana_sayfa():
    return render_template('index.html')

@app.route('/ihbar-et', methods=['POST'])
def ihbar_et():
    veri = request.json
    lat = veri['lat']
    lng = veri['lng']
    tur = veri['tur']
    zaman = datetime.now().strftime("%H:%M")
    
    baglanti = sqlite3.connect('ihbarlar.db')
    imlec = baglanti.cursor()
    imlec.execute("INSERT INTO cagrilanlar (lat, lng, zaman, tur) VALUES (?, ?, ?, ?)", (lat, lng, zaman, tur))
    baglanti.commit()
    yeni_id = imlec.lastrowid
    baglanti.close()
    
    return jsonify({"durum": "basarili", "zaman": zaman, "id": yeni_id, "tur": tur})

@app.route('/sil/<int:id>', methods=['POST'])
def sil(id):
    baglanti = sqlite3.connect('ihbarlar.db')
    imlec = baglanti.cursor()
    imlec.execute("DELETE FROM cagrilanlar WHERE rowid = ?", (id,))
    baglanti.commit()
    baglanti.close()
    return jsonify({"durum": "silindi"})

@app.route('/verileri-getir', methods=['GET'])
def verileri_getir():
    baglanti = sqlite3.connect('ihbarlar.db')
    imlec = baglanti.cursor()
    imlec.execute("SELECT rowid, lat, lng, zaman, tur FROM cagrilanlar ORDER BY rowid DESC")
    kayitlar = imlec.fetchall()
    baglanti.close()
    sonuc = [{'id': k[0], 'lat': k[1], 'lng': k[2], 'zaman': k[3], 'tur': k[4]} for k in kayitlar]
    return jsonify(sonuc)

# --- OTOMATİK BAŞLATMA VE QR KOD ---
if __name__ == '__main__':
    # 1. Ngrok tünelini aç (5000 portuna)
    public_url = ngrok.connect(5000).public_url
    print(f"\n=============================================")
    print(f"🌍 CANLI YAYIN BAŞLADI: {public_url}")
    print(f"=============================================\n")

    # 2. QR Kodu Oluştur ve Ekrana Bas
    qr = qrcode.make(public_url)
    print("📸 QR Kod oluşturuldu, ekrana açılıyor...")
    
    # QR kodu ayrı bir pencerede göster
    qr.show() 

    # 3. Sunucuyu başlat
    app.run(port=5000)