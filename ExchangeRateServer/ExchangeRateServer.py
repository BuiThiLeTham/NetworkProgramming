import socket
import random
from datetime import datetime

HOST = ''  # Empty string means listen on all interfaces
PORT = 2345

# Lưu trữ tỉ giá và thời gian
last_rates = None
last_time = None
cache_duration = 1  # Lưu trữ tỉ giá trong 1 giây

def generate_rates():
    global last_rates, last_time
    current_dt = datetime.now()
    current_time = current_dt.strftime("%Y-%m-%d %H:%M:%S")
    
    # Kiểm tra nếu tỉ giá đã được lưu và vẫn trong khoảng thời gian cache
    if last_time == current_time and last_rates:
        return last_rates
    
    # Tạo tỉ giá mới nếu chưa có hoặc thời gian đã thay đổi
    random.seed(current_time)
    tokyo = round(random.uniform(10000, 30000), 2)  # Nikkei-like
    newyork = round(random.uniform(20000, 40000), 2)  # Dow Jones-like
    hongkong = round(random.uniform(15000, 35000), 2)  # Hang Seng-like
    last_rates = f"Tokyo: {tokyo}, NewYork: {newyork}, HongKong: {hongkong}, Time: {current_time}"
    last_time = current_time
    return last_rates

# Create a UDP socket
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Allow port reuse
    s.bind((HOST, PORT))
    print(f"Server listening on port {PORT} (UDP)...")
    
    while True:
        data, addr = s.recvfrom(1024)  # Receive request (e.g., "GET_RATES")
        print(f"Received from {addr}: {data.decode()}")
        if data:
            response = generate_rates()
            s.sendto(response.encode(), addr)  # Send response back to client