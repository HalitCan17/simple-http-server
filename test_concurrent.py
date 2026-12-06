import socket, threading

def client(i):
    s = socket.create_connection(("localhost", 8080))
    s.sendall(b"GET /hello.txt HTTP/1.1\r\nHost: localhost\r\n\r\n")
    data = b""
    while chunk :=s.recv(4096):
        data += chunk
    print(i,data.split(b"\r\n")[0])
    s.close()

threads = [threading.Thread(target=client, args=(i,)) for i in range(5)]
for t in threads : t.start()
for t in threads : t.join()
