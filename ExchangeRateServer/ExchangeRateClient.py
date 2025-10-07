# ExchangeRateClient.py (với GUI sử dụng Tkinter)
# Script này chạy trên máy khách với giao diện cửa sổ.
# Nó gửi yêu cầu đến máy chủ mỗi giây để cập nhật tỉ giá và hiển thị trên GUI.
# Có nút Stop để dừng cập nhật.
import socket
import time
import threading
import tkinter as tk
from tkinter import messagebox

SERVER_HOST = '127.0.0.1'  # Thay đổi thành IP của máy chủ nếu không chạy trên localhost
SERVER_PORT = 2345
YEU_CAU = "GET_RATES"  # Thông điệp yêu cầu đơn giản

class ExchangeRateClientGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Exchange Rate Client")
        self.root.geometry("500x400")
        
        # Biến kiểm soát việc cập nhật
        self.running = False  # Ban đầu không chạy
        self.last_data = ""  # Lưu trữ dữ liệu cuối cùng nhận được
        
        # Frame chứa các nút
        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(pady=10)
        
        # Nút Run
        self.run_button = tk.Button(self.button_frame, text="Run", command=self.start_update, width=10)
        self.run_button.pack(side=tk.LEFT, padx=5)
        
        # Nút Stop
        self.stop_button = tk.Button(self.button_frame, text="Stop", command=self.stop_update, width=10)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # Text widget để hiển thị tỉ giá
        self.text_area = tk.Text(self.root, height=15, width=60, font=("Arial", 10))
        self.text_area.pack(pady=10)
        
        # Scrollbar cho text area
        self.scrollbar = tk.Scrollbar(self.root, command=self.text_area.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=self.scrollbar.set)
        
        # Label trạng thái
        self.status_label = tk.Label(self.root, text="Đã dừng. Nhấn Run để bắt đầu.", font=("Arial", 10))
        self.status_label.pack(pady=5)
        
        # Xử lý khi đóng cửa sổ
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.root.mainloop()
    
    def start_update(self):
        if not self.running:
            self.running = True
            self.status_label.config(text="Đang chạy...")
            self.run_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.update_thread = threading.Thread(target=self.update_rates)
            self.update_thread.start()
    
    def stop_update(self):
        if self.running:
            self.running = False
            self.status_label.config(text="Đã dừng. Nhấn Run để tiếp tục.")
            self.run_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            # Hiển thị thông báo và dữ liệu cuối cùng
            messagebox.showinfo("Thông báo", f"Đã dừng cập nhật tỉ giá.\nDữ liệu cuối cùng: {self.last_data}")
    
    def update_rates(self):
        # Create a UDP socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1)  # Set timeout to handle non-responsive server
        while self.running:
            try:
                # Send request to server
                s.sendto(YEU_CAU.encode(), (SERVER_HOST, SERVER_PORT))
                # Receive response
                du_lieu, _ = s.recvfrom(1024)
                du_lieu = du_lieu.decode()
                # Lưu dữ liệu cuối cùng
                self.last_data = du_lieu
                # Thêm dòng mới vào text area
                self.text_area.insert(tk.END, f"Received: {du_lieu}\n")
                # Tự động cuộn xuống dòng mới nhất
                self.text_area.see(tk.END)
            except socket.timeout:
                self.text_area.insert(tk.END, "Không nhận được phản hồi từ máy chủ. Đang thử lại...\n")
                self.text_area.see(tk.END)
            except Exception as e:
                self.text_area.insert(tk.END, f"Lỗi: {str(e)}\n")
                self.text_area.see(tk.END)
            time.sleep(1)  # Chờ 1 giây trước khi gửi yêu cầu tiếp
        s.close()  # Close socket when done
    
    def on_close(self):
        self.running = False
        self.root.destroy()

if __name__ == "__main__":
    ExchangeRateClientGUI()
    
# # ExchangeRateClient.py
# # This is the client script that runs on the client machine.
# # It sends a request to the server every second to update and display the exchange rates.

# import socket
# import time

# SERVER_HOST = '127.0.0.1'  # Change to the server's IP if not on localhost
# SERVER_PORT = 2345
# REQUEST = "GET_RATES"  # Simple request message
# #REQUEST: chuỗi yêu cầu mà client sẽ gửi đến server ("GET_RATES").
# # "GET_RATES" → lấy tỉ giá
# # "GET_TIME" → lấy giờ hiện tại
# # "EXIT" → ngắt kết nối
# while True:
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#             s.connect((SERVER_HOST, SERVER_PORT))
#             s.sendall(REQUEST.encode())
#             data = s.recv(1024)
#             print(f"Received: {data.decode()}")
#     except ConnectionRefusedError:
#         print("Server not available. Retrying...")
#     time.sleep(1)  # Wait 1 second before next request
#     #Nếu bỏ time.sleep(1): Client sẽ spam request liên tục.




# Cách phân biệt TCP và UDP trong code:
# 1. Ở bước tạo socket

# TCP (Transmission Control Protocol):

# socket(AF_INET, SOCK_STREAM, 0);


# SOCK_STREAM → TCP (dùng giao thức hướng kết nối).

# UDP (User Datagram Protocol):

# socket(AF_INET, SOCK_DGRAM, 0);


# SOCK_DGRAM → UDP (dùng gói tin, không kết nối).

# 👉 Điểm mấu chốt:

# TCP → SOCK_STREAM

# UDP → SOCK_DGRAM

# 2. Ở cách truyền/nhận dữ liệu

# TCP

# Có kết nối: connect(), listen(), accept()

# Gửi/nhận: send(), recv()

# Luồng dữ liệu liên tục, đảm bảo thứ tự, không mất gói.

# UDP

# Không cần kết nối: gửi trực tiếp với sendto(), nhận với recvfrom()

# Dữ liệu đi theo từng gói (datagram), có thể mất hoặc đến sai thứ tự.

# Không có listen() và accept()