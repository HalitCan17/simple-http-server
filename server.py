import socket
import threading
import os

from urllib.parse import unquote

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "www") # paylaşılan klasorun (www) tam yolu

MIME = {                                        # dosya uzantısından content-type eşleme
    ".html": "text/html; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
}


HOST = "0.0.0.0"                                #Tüm  ag arayuzlerinden baglantilari kabul et
PORT = 8080

def read_request(conn):                         # --istegi tam okuma fonksiyonu--
    data = b""                                  # Okuduğumuz parçaları biriktireceğimiz boş bayt dizisi
    while b"\r\n\r\n" not in data:              # başlıklar boş satırla biter
        chunk = conn.recv(1024)                 # en fazla 1024 bayt oku
        if not chunk:                           # Sonsuza kadar beklememek için döngüden çıkıyoruz
            break
        
        data+=chunk                             # Gelen parçayı biriktirdiğimize ekle.
        
        if len(data) >65536:                    # Güvenlik sınırı
            break
    return data

def make_response(status, body=b"", content_type="text/html; charset=utf-8", head_only=False):     # --cevap üreten yardımcı fonksiyon--
    reasons = {200 : "OK", 400: "Bad Request", 404: "Not Found", 405: "Method Not Allowed" }      # durum acıklamaları
    head= (
        f"HTTP/1.1 {status} {reasons[status]}\r\n"
        f"Content-Type:  {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    )
    if head_only:
        return head.encode()            # head_only true ise sadece baslıkları yolluyoruz
    return head.encode() + body         # Degilse (GET) baslık ve govdeyi birlikte dondurur

def parse_request(raw):                                     # --istek satırını ayrıştırma fonksiyonu--
    try:
        text = raw.decode("iso-8859-1")                     # baytları yazıya çevirir
        request_line = text.split("\r\n")[0]                # metni satırlara böler
        methotd, path, version = request_line.split(" ")    # istek satırını boşluklardan boler ve uç parcayi uc degiskene dagitir
    
    except ValueError:                                      # parcalama hata verirse none dondururuz
        return None
    
    if not version.startswith("HTTP/"):                     # sürüm HTTP/ ile baslamiyorsa hata döndürüyoruz
        return None
    
    return methotd, path, version                           # hata yoksa ücünü birlikte dondururz


def handle_request(method, path): # ayristirilmis istegi alıp dogru cevabi uretir
    if method not in ("GET", "HEAD"):
        return make_response(405, b"<h1> 405 Method Not Allowed </h1>")
    path = unquote(path.split("?")[0]) # adreste "?" varsa atip sadece dosya yolunu alir
    if path == "/":
        path ="/index.html"
    full = os.path.abspath(os.path.join(BASE_DIR, path.lstrip("/")))# istenen yolu www ile birlestir, ".." gibi parcalari cozup gercek dosya yolunu bul
    
    if not full.startswith(BASE_DIR + os.sep): # path traversal korumasi, bu kontrol ile sonucun www ile baslayip baslamadıgına
        return make_response(404, b"<h1> 404 Not Found</h1>")                   #bakip, baslamiyorsa dosyayi vermiyoruz
    
    if not os.path.isfile(full):
        return make_response(404, b"<h1> Not Found </h1>")
   
    with open(full, "rb") as f:
        body = f.read()
    ext = os.path.splitext(full)[1].lower()  # uzantıyı alip kücük harfe donusturuyoruz
    ctype = MIME.get(ext, "application/octet-stream") # uzantıya karşılık gelen Content-Type'ı sözlükten alıyoruz,
                                                                            #bulunamazsa varsayılanı kullan
    return make_response (200, body, ctype, head_only=(method=="HEAD") )   

def handle_client(conn, addr): # her istemci için ayri thread'de calisir
    try:
        conn.settimeout(10)   # 10 sn veri gelmezse vazgec
        raw = read_request(conn)
        if not raw:
            return 
        parsed = parse_request(raw)
        print(addr, parsed)
        if parsed is None:
            conn.sendall(make_response(400, b"<h1> Bad Request! </h1>"))
        else:
            method, path, version = parsed
            conn.sendall(handle_request(method,path))
    except (socket.timeout, ConnectionError) as e:   # zaman asimi veya ani kopma
        print(addr, "baglanti hatasi", e)
    except Exception as e:                          # beklenmeyen hata sunucuyu cokertmesin
        print(addr, "hata", e)   
    finally:
        conn.close()                                #ne olursa olsun baglantiyi kapat


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)             # IPv4 ,TCP Bağlantı ayarları
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)           # kapatıp açınca "port kullanımda" hatası vermesin
    srv.bind((HOST,PORT))                                               # Socketi adrese ve porta baglar
    srv.listen(10)                                                      # Dinlemeye başlar, 10 bekleme kuyruğu uzunluğu
    srv.settimeout(1)                                                   # Windows'ta Ctrl+C çalışsın diye
    print(f"Dinleniyor: {PORT}")
    
    while True:                                                         # Sunucu sürekli çalışssın , bir istekten sonra kapanmasın
        try:
            conn, addr = srv.accept()                                   # Bir istemci gelene kadar bekler
        except socket.timeout:
            continue                                       
        
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start() # handle_client fonksiyonunu ayri bir is parcaciginda calistirir
main()
