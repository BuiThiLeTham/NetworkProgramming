import socket
import struct
import sys
from multicast_config import MULTICAST_GROUPS, MULTICAST_PORT, BUFFER_SIZE

def get_selected_groups():
    """Yêu cầu người dùng nhập nhóm và kiểm tra tính hợp lệ."""
    print("Nhóm hiện có:", list(MULTICAST_GROUPS.keys()))
    while True:
        user_input = input("Nhập nhóm để tham gia (group1, group2, hoặc group1 group2): ").strip()
        if not user_input:
            print("Lỗi: Phải nhập ít nhất một nhóm!")
            continue
        
        selected_groups = user_input.split()
        invalid_groups = [group for group in selected_groups if group not in MULTICAST_GROUPS]
        
        if invalid_groups:
            print(f"Nhóm không hợp lệ: {invalid_groups}. Nhóm hiện có: {list(MULTICAST_GROUPS.keys())}")
            continue
        
        if len(selected_groups) == 0:
            print("Lỗi: Phải chọn ít nhất một nhóm!")
            continue
            
        return selected_groups

def main():
    # Yêu cầu người dùng nhập nhóm
    selected_groups = get_selected_groups()
    
    # Tạo socket UDP
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)

    # Cho phép nhiều tiến trình trên cùng máy sử dụng cùng cổng
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # Gắn socket vào cổng multicast
    sock.bind(('', MULTICAST_PORT))

    # Tham gia các nhóm multicast được chọn
    for group in selected_groups:
        group_ip = MULTICAST_GROUPS[group]
        mreq = struct.pack("4s4s", socket.inet_aton(group_ip), socket.inet_aton("0.0.0.0"))
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        print(f"Đã tham gia nhóm multicast {group} ({group_ip})")

    print(f"Đang lắng nghe tin nhắn tại cổng {MULTICAST_PORT} ...")
    while True:
        try:
            # Nhận dữ liệu và địa chỉ máy gửi
            data, sender_addr = sock.recvfrom(BUFFER_SIZE)
            message = data.decode('utf-8')
            sender_ip, _ = sender_addr
            print(f"\n[Tin nhắn từ {sender_ip}] {message}")
        except KeyboardInterrupt:
            print("\nTắt chương trình nhận tin nhắn...")
            break
        except Exception as e:
            print(f"Lỗi khi nhận dữ liệu: {e}")

if __name__ == "__main__":
    main()












    # 4s4s = 4 byte cho địa chỉ nhóm + 4 byte cho địa chỉ mạng cục bộ.