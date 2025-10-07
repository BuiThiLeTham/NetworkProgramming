import socket
import sys
import struct
from multicast_config import MULTICAST_GROUPS, MULTICAST_PORT

def send_unicast(target_ip: str, message: str):
    """Gửi tin nhắn unicast đến một địa chỉ IP cụ thể."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(message.encode('utf-8'), (target_ip, MULTICAST_PORT))
    print(f"Đã gửi unicast đến {target_ip}: {message}")
    sock.close()

def send_multicast(group_ip: str, message: str):
    """Gửi tin nhắn multicast đến một nhóm cụ thể."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Đặt TTL = 1 để giữ gói tin trong mạng cục bộ
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, struct.pack('b', 1))
    sock.sendto(message.encode('utf-8'), (group_ip, MULTICAST_PORT))
    print(f"Đã gửi multicast đến nhóm {group_ip}: {message}")
    sock.close()

def print_usage():
    print("Cách sử dụng: net_send {IP | group1 | group2 | *} message")
    print("   IP     – gửi unicast đến một máy cụ thể")
    print("   group1 – gửi multicast đến nhóm group1 (239.0.0.1)")
    print("   group2 – gửi multicast đến nhóm group2 (239.0.0.2)")
    print("   *      – gửi multicast đến tất cả các nhóm")
    sys.exit(1)

def main():
    if len(sys.argv) < 3:
        print_usage()

    target = sys.argv[1]
    message = " ".join(sys.argv[2:])

    # Kiểm tra xem target có phải là địa chỉ IP hợp lệ không
    def is_ip(addr):
        try:
            socket.inet_aton(addr)
            return True
        except OSError:
            return False

    if is_ip(target):
        send_unicast(target, message)
    elif target in MULTICAST_GROUPS:
        send_multicast(MULTICAST_GROUPS[target], message)
    elif target == "*":
        for group_ip in MULTICAST_GROUPS.values():
            send_multicast(group_ip, message)
    else:
        print(f"Mục tiêu không hợp lệ '{target}'. Hãy dùng IP, 'group1', 'group2' hoặc '*'.")
        print_usage()

if __name__ == "__main__":
    main()