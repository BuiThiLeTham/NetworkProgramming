import socket
import threading
import json

class ChatServer:
    def __init__(self, host='127.0.0.1', port=5000):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((host, port))
        self.server_socket.listen(5)
        self.clients = {}  # lưu danh sách {username: (socket, address, p2p_port)}
        print(f"Server started on {host}:{port}")

    def start(self):
        while True:
            try:
                client_socket, addr = self.server_socket.accept()
                threading.Thread(target=self.handle_client, args=(client_socket, addr), daemon=True).start()
            except:
                print("Server stopped")
                break

    def handle_client(self, client_socket, addr):
        try:
            data = client_socket.recv(1024).decode()
            msg = json.loads(data)
            if msg['type'] == 'login':
                username = msg['username']
                p2p_port = msg['p2p_port']

                if username in self.clients:
                    client_socket.send(json.dumps({'status': 'error', 'message': 'Username already taken'}).encode())
                    client_socket.close()
                    return

                # Lưu thông tin client
                self.clients[username] = (client_socket, addr, p2p_port)

                # In ra server console
                print(f"[LOGIN] {username} from {addr}, p2p_port={p2p_port}")

                # Gửi danh sách client hiện tại về cho client vừa đăng nhập
                client_socket.send(json.dumps({
                    'status': 'success',
                    'clients': {name: port for name, (_, _, port) in self.clients.items()}
                }).encode())

                # Thông báo cho tất cả client
                self.broadcast(json.dumps({
                    'type': 'update',
                    'clients': {name: port for name, (_, _, port) in self.clients.items()},
                    'system': f"{username} has joined the chat."
                }))

                # Lắng nghe các request khác
                while True:
                    data = client_socket.recv(1024).decode()
                    msg = json.loads(data)
                    if msg['type'] == 'logout':
                        # Xóa client khi logout
                        if username in self.clients:
                            del self.clients[username]
                        print(f"[LOGOUT] {username} from {addr}")

                        self.broadcast(json.dumps({
                            'type': 'update',
                            'clients': {name: port for name, (_, _, port) in self.clients.items()},
                            'system': f"{username} has left the chat."
                        }))
                        client_socket.close()
                        break
            else:
                client_socket.close()
        except Exception as e:
            print(f"[ERROR] {e}")
            client_socket.close()

    def broadcast(self, message):
        """Gửi message đến tất cả client còn online"""
        for client in list(self.clients.values()):
            try:
                client[0].send(message.encode())
            except:
                pass

if __name__ == "__main__":
    server = ChatServer()
    server.start()
