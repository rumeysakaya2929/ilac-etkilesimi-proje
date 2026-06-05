import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:mobile_scanner/mobile_scanner.dart';
import 'package:flutter_markdown/flutter_markdown.dart';

void main() {
  runApp(const AkilliEczanemApp());
}

class AkilliEczanemApp extends StatelessWidget {
  const AkilliEczanemApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Akıllı İlaç Asistanı',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        primarySwatch: Colors.teal,
        useMaterial3: true,
      ),
      // Artık doğrudan Profil Oluşturma ile başlıyoruz, şifre ekranı kalktı!
      home: const ProfilOlusturmaEkrani(),
    );
  }
}

// ==========================================
// 1. PROFİL OLUŞTURMA EKRANI
// ==========================================
class ProfilOlusturmaEkrani extends StatefulWidget {
  const ProfilOlusturmaEkrani({super.key});

  @override
  State<ProfilOlusturmaEkrani> createState() => _ProfilOlusturmaEkraniState();
}

class _ProfilOlusturmaEkraniState extends State<ProfilOlusturmaEkrani> {
  final _adController = TextEditingController();
  final _tcController = TextEditingController();
  final _yasController = TextEditingController();
  final _kanController = TextEditingController();
  final _kiloController = TextEditingController();
  final _boyController = TextEditingController();

  void _profiliKaydetVeDevamEt() {
    if (_adController.text.isEmpty || _tcController.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Lütfen en azından Ad Soyad ve TC giriniz.')));
      return;
    }

    Map<String, String> kullaniciBilgileri = {
      'adSoyad': _adController.text,
      'tc': _tcController.text,
      'yas': _yasController.text.isNotEmpty ? _yasController.text : "-",
      'kan': _kanController.text.isNotEmpty ? _kanController.text : "-",
      'kilo': _kiloController.text.isNotEmpty ? _kiloController.text : "-",
      'boy': _boyController.text.isNotEmpty ? _boyController.text : "-",
    };

    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (context) => AnaEkran(kullaniciData: kullaniciBilgileri)),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Sağlık Profilinizi Oluşturun"), backgroundColor: Colors.teal, foregroundColor: Colors.white),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Text("Daha doğru analiz için bilgilerinizi giriniz:", style: TextStyle(fontSize: 16)),
            const SizedBox(height: 20),
            TextField(controller: _adController, decoration: const InputDecoration(labelText: "Ad Soyad", border: OutlineInputBorder())),
            const SizedBox(height: 10),
            TextField(controller: _tcController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: "TC Kimlik No", border: OutlineInputBorder())),
            const SizedBox(height: 10),
            Row(
              children: [
                Expanded(child: TextField(controller: _yasController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: "Yaş", border: OutlineInputBorder()))),
                const SizedBox(width: 10),
                Expanded(child: TextField(controller: _kanController, decoration: const InputDecoration(labelText: "Kan Grubu", border: OutlineInputBorder()))),
              ],
            ),
            const SizedBox(height: 10),
            Row(
              children: [
                Expanded(child: TextField(controller: _kiloController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: "Kilo (kg)", border: OutlineInputBorder()))),
                const SizedBox(width: 10),
                Expanded(child: TextField(controller: _boyController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: "Boy (cm)", border: OutlineInputBorder()))),
              ],
            ),
            const SizedBox(height: 30),
            SizedBox(
              width: double.infinity,
              height: 50,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(backgroundColor: Colors.teal, foregroundColor: Colors.white),
                onPressed: _profiliKaydetVeDevamEt,
                child: const Text("Kaydet ve Uygulamaya Başla", style: TextStyle(fontSize: 18)),
              ),
            )
          ],
        ),
      ),
    );
  }
}

// ==========================================
// 2. ANA EKRAN VE ALT MENÜ YÖNETİMİ
// ==========================================
class AnaEkran extends StatefulWidget {
  final Map<String, String> kullaniciData;
  const AnaEkran({super.key, required this.kullaniciData});

  @override
  State<AnaEkran> createState() => _AnaEkranState();
}

class _AnaEkranState extends State<AnaEkran> {
  int _seciliSayfa = 0;
  bool _barkodTarandiMi = false; 

  List<Map<String, dynamic>> dolaptakiIlaclar = [
    {'ad': 'Parol 500mg', 'kullanim': 'Günde 2 Kez'},
    {'ad': 'Aspirin 100mg', 'kullanim': 'Günde 1 Kez'},
  ];
  List<String> analizSepeti = [];

  @override
  Widget build(BuildContext context) {
    final List<Widget> sayfalar = [
      _buildDolabimSayfasi(),
      _buildBarkodSayfasi(),
      _buildSepetSayfasi(),
    ];

    return Scaffold(
      appBar: AppBar(
        title: const Text('Akıllı Dijital Asistan', style: TextStyle(fontWeight: FontWeight.bold)),
        backgroundColor: Colors.teal,
        foregroundColor: Colors.white,
      ),
      body: sayfalar[_seciliSayfa],
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _seciliSayfa,
        onTap: (index) {
          setState(() {
            _seciliSayfa = index;
            _barkodTarandiMi = false; 
          });
        },
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.medical_services), label: 'Dolabım'),
          BottomNavigationBarItem(icon: Icon(Icons.qr_code_scanner), label: 'Barkod Okut'),
          BottomNavigationBarItem(icon: Icon(Icons.shopping_basket), label: 'Analiz Sepeti'),
        ],
      ),
    );
  }

  // ==========================================
  // DOLABIM SEKMESİ
  // ==========================================
  Widget _buildDolabimSayfasi() {
    return Column(
      children: [
        Card(
          elevation: 4,
          margin: const EdgeInsets.all(16),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                Row(
                  children: [
                    CircleAvatar(radius: 35, backgroundColor: Colors.teal.shade100, child: const Icon(Icons.person, size: 45, color: Colors.teal)),
                    const SizedBox(width: 15),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(widget.kullaniciData['adSoyad']!, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                        Text("TC: ${widget.kullaniciData['tc']}", style: const TextStyle(color: Colors.grey, fontSize: 16)),
                      ],
                    ),
                  ],
                ),
                const Divider(height: 30, thickness: 1),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: [
                    _infoSutunu("Yaş", widget.kullaniciData['yas']!),
                    _infoSutunu("Kan", widget.kullaniciData['kan']!),
                    _infoSutunu("Kilo", widget.kullaniciData['kilo']!),
                    _infoSutunu("Boy", widget.kullaniciData['boy']!),
                  ],
                )
              ],
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 8.0),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text("Kayıtlı İlaçlarım", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.teal)),
              TextButton.icon(
                onPressed: () => _manuelIlacEkleDialog(context),
                icon: const Icon(Icons.add_circle, color: Colors.teal),
                label: const Text("Manuel Ekle", style: TextStyle(color: Colors.teal, fontWeight: FontWeight.bold)),
              )
            ],
          ),
        ),
        Expanded(
          child: ListView.builder(
            itemCount: dolaptakiIlaclar.length,
            itemBuilder: (context, index) {
              final ilac = dolaptakiIlaclar[index];
              final ad = ilac['ad'] as String;
              final sepetteMi = analizSepeti.contains(ad);

              return Card(
                margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                elevation: 2,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                child: ListTile(
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  leading: Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(color: Colors.teal.shade50, borderRadius: BorderRadius.circular(10)),
                    child: const Icon(Icons.medication, color: Colors.teal, size: 30),
                  ),
                  title: Text(ad, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                  subtitle: Text(ilac['kullanim'], style: TextStyle(color: Colors.grey[700])),
                  trailing: Transform.scale(
                    scale: 1.3,
                    child: Checkbox(
                      value: sepetteMi,
                      activeColor: Colors.teal,
                      onChanged: (bool? value) {
                        setState(() {
                          if (value == true) {
                            analizSepeti.add(ad);
                          } else {
                            analizSepeti.remove(ad);
                          }
                        });
                      },
                    ),
                  ),
                ),
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _infoSutunu(String baslik, String deger) {
    return Column(
      children: [
        Text(baslik, style: const TextStyle(color: Colors.grey, fontSize: 14)),
        const SizedBox(height: 4),
        Text(deger, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
      ],
    );
  }

  void _manuelIlacEkleDialog(BuildContext context) {
    TextEditingController adController = TextEditingController();
    TextEditingController dozController = TextEditingController();
    showDialog(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: const Text("Yeni İlaç Ekle"),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(controller: adController, decoration: const InputDecoration(labelText: "İlaç Adı (Örn: Parol 500mg)")),
              // UX açısından güncellenen kısım: Opsiyonel ve açıklayıcı
              TextField(controller: dozController, decoration: const InputDecoration(labelText: "Kullanım Sıklığı (Opsiyonel)", hintText: "Örn: Günde 2 kez (veya boş bırakın)")),
            ],
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(context), child: const Text("İptal")),
            ElevatedButton(
              onPressed: () {
                if (adController.text.isNotEmpty) {
                  setState(() {
                    dolaptakiIlaclar.add({'ad': adController.text, 'kullanim': dozController.text.isNotEmpty ? dozController.text : 'Belirtilmedi'});
                  });
                  Navigator.pop(context);
                }
              },
              child: const Text("Ekle"),
            ),
          ],
        );
      },
    );
  }

  // ==========================================
  // BARKOD KAMERASI SEKMESİ
  // ==========================================
  Widget _buildBarkodSayfasi() {
    return Column(
      children: [
        const Padding(
          padding: EdgeInsets.all(16.0),
          child: Text(
            "İlacın barkodunu veya karekodunu kameraya okutun",
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            textAlign: TextAlign.center,
          ),
        ),
        Expanded(
          flex: 4,
          child: Container(
            width: double.infinity, 
            margin: const EdgeInsets.symmetric(horizontal: 16),
            decoration: BoxDecoration(
              border: Border.all(color: Colors.teal, width: 4),
              borderRadius: BorderRadius.circular(12),
            ),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: MobileScanner(
                onDetect: (capture) {
                  if (_barkodTarandiMi) return; 

                  final List<Barcode> barcodes = capture.barcodes;
                  for (final barcode in barcodes) {
                    if (barcode.rawValue != null) {
                      _barkodIsle(barcode.rawValue!);
                      break; 
                    }
                  }
                },
              ),
            ),
          ),
        ),
        const Expanded(
          flex: 1,
          child: Center(
            child: Icon(Icons.document_scanner, size: 50, color: Colors.teal),
          ),
        )
      ],
    );
  }

  void _barkodIsle(String kod) {
    setState(() {
      _barkodTarandiMi = true; 
      
      Map<String, String> barkodVeritabani = {
        "8699536010414": "Parol 500mg",
        "8699541091057": "Aspirin 100mg",
        "8699514010641": "Arveles 25mg",
        "6112292175220": "Benim İlacım 100mg", 
      };

      String yeniIlacAdi = barkodVeritabani[kod] ?? "Bilinmeyen İlaç (Kod: $kod)";
      
      dolaptakiIlaclar.add({
        'ad': yeniIlacAdi,
        'kullanim': 'Günde 1 Kez' // Varsayılan doz
      });
    });

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('Sisteme Eklendi: $kod'),
        backgroundColor: Colors.green,
      ),
    );

    Future.delayed(const Duration(seconds: 1), () {
      setState(() {
        _seciliSayfa = 0; 
      });
    });
  }

  // ==========================================
  // SEPET EKRANI
  // ==========================================
  Widget _buildSepetSayfasi() {
    return Column(
      children: [
        const Padding(padding: EdgeInsets.all(15.0), child: Text("Beraber kullanılacak ilaçları seçtiniz. Analiz için butona basın.", textAlign: TextAlign.center)),
        Expanded(
          child: ListView.builder(
            itemCount: analizSepeti.length,
            itemBuilder: (context, index) {
              return ListTile(
                leading: const Icon(Icons.check_circle, color: Colors.teal),
                title: Text(analizSepeti[index], style: const TextStyle(fontWeight: FontWeight.bold)),
                trailing: IconButton(
                  icon: const Icon(Icons.delete, color: Colors.red),
                  onPressed: () {
                    setState(() {
                      analizSepeti.removeAt(index);
                    });
                  },
                ),
              );
            },
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(16.0),
          child: SizedBox(
            width: double.infinity,
            height: 50,
            child: ElevatedButton(
              style: ElevatedButton.styleFrom(backgroundColor: Colors.teal),
              onPressed: analizSepeti.length < 2 ? null : () => _analiziBaslat(context),
              child: const Text("Takvimli Analizi Başlat", style: TextStyle(fontSize: 18, color: Colors.white)),
            ),
          ),
        )
      ],
    );
  }

  Future<void> _analiziBaslat(BuildContext context) async {
    showDialog(context: context, barrierDismissible: false, builder: (context) => const Center(child: CircularProgressIndicator()));
    
    final url = Uri.parse('https://rmysa3-ilac-etkilesim-api.hf.space/sorgula');
    
    try {
      final response = await http.post(url, headers: {'Content-Type': 'application/json'}, body: jsonEncode({'ilac_listesi': analizSepeti}));
      if (context.mounted) Navigator.pop(context);
      if (response.statusCode == 200) {
        final data = jsonDecode(utf8.decode(response.bodyBytes));
        if (context.mounted) Navigator.push(context, MaterialPageRoute(builder: (context) => SonucEkrani(raporMetni: data['cevap'])));
      } else {
        _hataGoster("API Hatası: ${response.statusCode}");
      }
    } catch (e) {
      if (context.mounted) Navigator.pop(context);
      _hataGoster("Bağlantı Hatası: Lütfen internetinizi veya API'yi kontrol edin.");
    }
  }
  void _hataGoster(String mesaj) {
    if (context.mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(mesaj)));
  }
}

// ==========================================
// 3. SONUÇ EKRANI (Markdown Destekli)
// ==========================================
class SonucEkrani extends StatelessWidget {
  final String raporMetni;
  const SonucEkrani({super.key, required this.raporMetni});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Kullanım Planı'), backgroundColor: Colors.teal, foregroundColor: Colors.white),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.calendar_month, size: 40, color: Colors.teal),
                SizedBox(width: 10),
                Text("Günlük Saatli Plan", style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
              ],
            ),
            const Divider(thickness: 2),
            const SizedBox(height: 10),
            MarkdownBody(
              data: raporMetni,
              selectable: true, 
              styleSheet: MarkdownStyleSheet(
                p: const TextStyle(fontSize: 16, height: 1.8,color: Colors.black87),
                strong: const TextStyle(fontWeight: FontWeight.bold, color: Colors.teal),
                h1: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.teal),
                h2: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: Colors.teal),
                h3: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.teal),
                listBullet: const TextStyle(color: Colors.teal, fontSize: 18),
              ),
            ),
          ],
        ),
      ),
    );
  }
}