import socket
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
import json
import random
import time

class ChatClient:
    def __init__(self, master):
        self.master = master
        self.master.title("P2P Chat Application")
        self.master.geometry("600x500")
        self.master.configure(bg="#f0f2f5")
        self.username = None
        self.server_host = '127.0.0.1'
        self.server_port = 5000
        self.p2p_port = None
        self.clients = {}
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.p2p_server_socket = None
        self.running = True
        self.server_connected = False  # Trạng thái kết nối với server

        # Gắn sự kiện đóng cửa sổ vào phương thức logout
        self.master.protocol("WM_DELETE_WINDOW", self.logout)

        # Style configuration
        self.style_config = {
            'bg': '#ffffff',
            'fg': '#333333',
            'button_bg': '#4CAF50',
            'button_fg': 'white',
            'font': ('Helvetica', 12),
            'entry_width': 30
        }

        # Login frame
        self.login_frame = tk.Frame(master, bg="#f0f2f5", pady=20)
        tk.Label(
            self.login_frame, 
            text="Enter Username:", 
            font=('Helvetica', 14, 'bold'),
            bg="#f0f2f5"
        ).grid(row=0, column=0, columnspan=2, pady=10)
        self.username_entry = tk.Entry(
            self.login_frame, 
            width=self.style_config['entry_width'],
            font=self.style_config['font']
        )
        self.username_entry.grid(row=1, column=0, columnspan=2, padx=10, pady=5)
        tk.Button(
            self.login_frame,
            text="Login",
            bg=self.style_config['button_bg'],
            fg=self.style_config['button_fg'],
            font=self.style_config['font'],
            command=self.login
        ).grid(row=2, column=0, columnspan=2, pady=10)
        self.login_frame.pack(pady=50)

        # Chat frame
        self.chat_frame = tk.Frame(master, bg="#f0f2f5", padx=10, pady=10)
        
        # Username label
        self.username_label = tk.Label(
            self.chat_frame,
            text="Logged in as: Not logged in",
            font=('Helvetica', 12, 'bold'),
            bg="#f0f2f5",
            fg="#4CAF50"
        )
        self.username_label.grid(row=0, column=0, columnspan=2, pady=5)
        
        # Online users panel
        tk.Label(
            self.chat_frame,
            text="Online Users",
            font=('Helvetica', 12, 'bold'),
            bg="#f0f2f5"
        ).grid(row=1, column=0, pady=5)
        self.online_listbox = tk.Listbox(
            self.chat_frame,
            height=15,
            width=20,
            font=self.style_config['font'],
            bg="#ffffff",
            selectbackground="#4CAF50"
        )
        self.online_listbox.grid(row=2, column=0, padx=5, sticky="ns")
        
        # Chat area
        tk.Label(
            self.chat_frame,
            text="Chat Messages",
            font=('Helvetica', 12, 'bold'),
            bg="#f0f2f5"
        ).grid(row=1, column=1, pady=5)
        self.chat_text = scrolledtext.ScrolledText(
            self.chat_frame,
            height=15,
            width=40,
            font=self.style_config['font'],
            bg="#ffffff",
            wrap=tk.WORD
        )
        self.chat_text.grid(row=2, column=1, padx=5)
        
        # Message input
        self.msg_entry = tk.Entry(
            self.chat_frame,
            width=40,
            font=self.style_config['font']
        )
        self.msg_entry.grid(row=3, column=1, padx=5, pady=5)
        
        # Buttons
        tk.Button(
            self.chat_frame,
            text="Send",
            bg=self.style_config['button_bg'],
            fg=self.style_config['button_fg'],
            font=self.style_config['font'],
            command=self.send_message
        ).grid(row=4, column=1, sticky="w", padx=5, pady=5)
        tk.Button(
            self.chat_frame,
            text="Send to All",
            bg="#2196F3",
            fg="white",
            font=self.style_config['font'],
            command=self.send_to_all
        ).grid(row=4, column=1, sticky="w", padx=80, pady=5)
        tk.Button(
            self.chat_frame,
            text="Logout",
            bg="#ff4444",
            fg="white",
            font=self.style_config['font'],
            command=self.logout
        ).grid(row=4, column=1, sticky="e", padx=5, pady=5)

    def login(self):
        self.username = self.username_entry.get().strip()
        if not self.username:
            messagebox.showerror("Error", "Please enter a username")
            return
        self.p2p_port = random.randint(6000, 7000)
        while not self.is_port_available(self.p2p_port):
            self.p2p_port = random.randint(6000, 7000)
        try:
            self.socket.connect((self.server_host, self.server_port))
            self.socket.send(json.dumps({
                'type': 'login',
                'username': self.username,
                'p2p_port': self.p2p_port
            }).encode())
            response = json.loads(self.socket.recv(1024).decode())
            if response['status'] == 'success':
                self.clients = response['clients']
                self.server_connected = True
                self.update_online_list()
                self.username_label.config(text=f"Logged in as: {self.username}")
                self.master.title(f"P2P Chat Application - {self.username}")
                self.login_frame.pack_forget()
                self.chat_frame.pack(fill=tk.BOTH, expand=True)
                threading.Thread(target=self.receive_server_messages, daemon=True).start()
                self.start_p2p_server()
            else:
                messagebox.showerror("Error", response['message'])
                self.socket.close()
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot connect to server: {str(e)}")
            self.socket.close()
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def is_port_available(self, port):
        test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            test_socket.bind(('127.0.0.1', port))
            test_socket.close()
            return True
        except:
            return False

    def receive_server_messages(self):
        while self.running and self.server_connected:
            try:
                data = self.socket.recv(1024).decode()
                if not data:
                    self.handle_server_disconnect()
                    break
                msg = json.loads(data)
                if msg['type'] == 'update':
                    self.clients = msg['clients']
                    self.update_online_list()
                    if 'system' in msg:
                        self.chat_text.insert(tk.END, f"System: {msg['system']}\n")
                        self.chat_text.see(tk.END)
            except Exception as e:
                self.handle_server_disconnect()
                break

    def handle_server_disconnect(self):
        """Xử lý khi server ngắt kết nối, bắt đầu ping P2P"""
        if self.server_connected:
            self.server_connected = False
            self.chat_text.insert(tk.END, "System: Server disconnected. Using P2P mode to maintain communication.\n")
            self.chat_text.see(tk.END)
            try:
                self.socket.close()
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            except:
                pass
            # Bắt đầu ping các client để cập nhật danh sách
            threading.Thread(target=self.ping_clients, daemon=True).start()

    def ping_clients(self):
        """Ping các client để kiểm tra trạng thái online"""
        while self.running and not self.server_connected:
            if not self.clients or len(self.clients) <= 1:
                time.sleep(5)
                continue
            failed_recipients = []
            for recipient, port in list(self.clients.items()):
                if recipient != self.username:
                    try:
                        peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        peer_socket.settimeout(3)
                        peer_socket.connect(('127.0.0.1', port))
                        peer_socket.send(json.dumps({
                            'type': 'ping',
                            'sender': self.username
                        }).encode())
                        response = peer_socket.recv(1024).decode()
                        msg = json.loads(response)
                        if msg['type'] != 'pong':
                            failed_recipients.append(recipient)
                        peer_socket.close()
                    except:
                        failed_recipients.append(recipient)
            if failed_recipients:
                for recipient in failed_recipients:
                    self.clients.pop(recipient, None)
                    self.chat_text.insert(tk.END, f"System: {recipient} is offline\n")
                    self.chat_text.see(tk.END)
                self.update_online_list()
            time.sleep(5)  # Ping mỗi 5 giây

    def update_online_list(self):
        """Cập nhật danh sách người dùng online trên giao diện"""
        self.online_listbox.delete(0, tk.END)
        for client in sorted(self.clients.keys()):
            if client != self.username:
                self.online_listbox.insert(tk.END, client)
        self.chat_text.see(tk.END)

    def send_message(self):
        if not self.online_listbox.curselection():
            messagebox.showwarning("Warning", "Please select a recipient before sending a message")
            return
        recipient = self.online_listbox.get(tk.ACTIVE)
        message = self.msg_entry.get().strip()
        if not message:
            messagebox.showwarning("Warning", "Please enter a message to send")
            return
        if recipient not in self.clients:
            self.chat_text.insert(tk.END, f"System: {recipient} is offline\n")
            self.chat_text.see(tk.END)
            self.clients.pop(recipient, None)
            self.update_online_list()
            return
        try:
            peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            peer_socket.settimeout(3)
            peer_socket.connect(('127.0.0.1', self.clients[recipient]))
            peer_socket.send(json.dumps({
                'type': 'message',
                'sender': self.username,
                'message': message
            }).encode())
            peer_socket.close()
            self.chat_text.insert(tk.END, f"You to {recipient}: {message}\n")
            self.chat_text.see(tk.END)
        except Exception as e:
            self.chat_text.insert(tk.END, f"System: Failed to send message to {recipient}: {str(e)}\n")
            self.chat_text.see(tk.END)
            self.clients.pop(recipient, None)
            self.update_online_list()
        self.msg_entry.delete(0, tk.END)

    def send_to_all(self):
        message = self.msg_entry.get().strip()
        if not message:
            messagebox.showwarning("Warning", "Please enter a message to send")
            return
        if not self.clients or len(self.clients) == 1:  # Chỉ có bản thân
            self.chat_text.insert(tk.END, "System: No other users online\n")
            self.chat_text.see(tk.END)
            return
        failed_recipients = []
        for recipient, port in list(self.clients.items()):
            if recipient != self.username:
                try:
                    peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    peer_socket.settimeout(3)
                    peer_socket.connect(('127.0.0.1', port))
                    peer_socket.send(json.dumps({
                        'type': 'message',
                        'sender': self.username,
                        'message': message
                    }).encode())
                    peer_socket.close()
                except Exception as e:
                    failed_recipients.append(recipient)
                    self.chat_text.insert(tk.END, f"System: Failed to send message to {recipient}: {str(e)}\n")
                    self.chat_text.see(tk.END)
        if failed_recipients:
            for recipient in failed_recipients:
                self.clients.pop(recipient, None)
            self.update_online_list()
        self.chat_text.insert(tk.END, f"You to all: {message}\n")
        self.chat_text.see(tk.END)
        self.msg_entry.delete(0, tk.END)

    def logout(self):
        """Đóng ứng dụng hoàn toàn khi logout hoặc nhấn X đỏ"""
        self.running = False
        self.server_connected = False
        try:
            if self.username:
                self.socket.send(json.dumps({'type': 'logout'}).encode())
        except:
            pass
        try:
            self.socket.close()
        except:
            pass
        try:
            if self.p2p_server_socket:
                self.p2p_server_socket.close()
        except:
            pass
        self.clients.clear()
        self.update_online_list()
        self.username_label.config(text="Logged in as: Not logged in")
        self.master.title("P2P Chat Application")
        self.master.destroy()  # Đóng cửa sổ hoàn toàn

    def start_p2p_server(self):
        try:
            self.p2p_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.p2p_server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.p2p_server_socket.bind(('127.0.0.1', self.p2p_port))
            self.p2p_server_socket.listen(5)
            threading.Thread(target=self.accept_p2p_connections, args=(self.p2p_server_socket,), daemon=True).start()
        except Exception as e:
            self.chat_text.insert(tk.END, f"System: Failed to start P2P server: {str(e)}\n")
            self.chat_text.see(tk.END)

    def accept_p2p_connections(self, server_socket):
        while self.running:
            try:
                client_socket, addr = server_socket.accept()
                threading.Thread(target=self.handle_p2p_message, args=(client_socket,), daemon=True).start()
            except:
                break

    def handle_p2p_message(self, client_socket):
        try:
            data = client_socket.recv(1024).decode()
            if data:
                msg = json.loads(data)
                if msg['type'] == 'message':
                    self.chat_text.insert(tk.END, f"{msg['sender']}: {msg['message']}\n")
                    self.chat_text.see(tk.END)
                elif msg['type'] == 'ping':
                    # Phản hồi ping bằng pong
                    client_socket.send(json.dumps({
                        'type': 'pong',
                        'sender': self.username
                    }).encode())
            client_socket.close()
        except:
            client_socket.close()

if __name__ == "__main__":
    root = tk.Tk()
    client = ChatClient(root)
    root.mainloop()