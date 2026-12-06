# Basit HTTP Sunucusu (Python Soketleri)

Bilgisayar Ağları dersi, Proje 5. Python `socket` modülüyle, hazır web çatısı kullanmadan yazılmış basit bir HTTP/1.1 sunucusudur.

## Gereksinimler
- Python 3.8 veya üstü (harici kütüphane gerekmez)
- Test için: curl (Windows'ta `curl.exe`), tarayıcı

## Klasör Yapısı
- `server.py`: Sunucu kodu
- `test_concurrent.py`: 5 eşzamanlı istemci testi
- `www/`: Sunulan dosyalar (index.html, hello.txt, resim.png)
- `proje-test/`: Test ekran görüntüleri

## Çalıştırma
    python server.py

Sunucu 8080 portunu dinler (`Dinleniyor: 8080`). Tarayıcıda `http://localhost:8080` adresini aç. Durdurmak için Ctrl+C.

## Desteklenen Özellikler
- GET ve HEAD metotları (HEAD: aynı başlıklar, gövde yok)
- Durum kodları: 200 OK, 400 Bad Request, 404 Not Found, 405 Method Not Allowed
- Content-Type (dosya uzantısına göre: html, txt, css, jpg, png, gif) ve Content-Length başlıkları
- İstek, `\r\n\r\n` görülene kadar parça parça okunur (TCP bayt akışıdır)
- Her istemci ayrı thread'de çalışır, en az 5 eşzamanlı istemci desteklenir
- Hatalı veya ani kopan bağlantılar sunucuyu çökertmez (try/except/finally, 10 sn zaman aşımı)
- Sadece `www/` klasörü sunulur, `..` ile dışarı çıkma engellenir
- Her cevaptan sonra bağlantı kapatılır (Connection: close)

## Örnek Komutlar
    curl.exe -i http://localhost:8080/hello.txt          # 200 OK, başlık ve gövde
    curl.exe -I http://localhost:8080/hello.txt          # HEAD, sadece başlık
    curl.exe -i http://localhost:8080/yok.html           # 404
    curl.exe -i -X POST http://localhost:8080/           # 405
    curl.exe -i --path-as-is http://localhost:8080/../server.py   # 404, dizin dışı erişim engeli
    python test_concurrent.py                            # 5 eşzamanlı istemci
    curl.exe -o out.bin http://localhost:8080/buyuk.bin  # büyük dosya

400 testi (bozuk istek):
    python -c "import socket; s=socket.create_connection(('localhost',8080)); s.sendall(b'BOZUK\r\n\r\n'); print(s.recv(1024)); s.close()"

Başka cihazdan erişim: `http://<sunucu-IP>:8080` (aynı ağda). WSL'den test için Windows IP'si `ip route show | grep default` ile bulunur.

## Testler
Ekran görüntüleri `proje-test/` klasöründedir (01_get_200 ... 12_wsl_vm_erisim): GET, HEAD, 404, 405, dizin dışı erişim, eşzamanlı istemciler, ani kopma, yarım istek, 400, tarayıcı, büyük dosya, farklı ortamdan (WSL) erişim.

## Sınırlamalar
Keep-alive, POST, HTTPS ve sıkıştırma desteklenmez.

## Kaynaklar ve Yapay Zeka Kullanımı
Python socket ve threading belgeleri, RFC 9110/9112. Kod geliştirme sürecinde açıklama ve hata ayıklama için Claude (Anthropic) kullanıldı.