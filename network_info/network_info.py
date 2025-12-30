import redis
import requests
import socket
import sys

REDIS_HOST = '103.176.147.106'
REDIS_PORT = 63790
REDIS_USER = 'viais'
REDIS_PASS = '1234Qwer!'
REDIS_KEY = 'QNG:TOVO'

def get_lan_ip():
    """Lấy địa chỉ IP Local (LAN)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Không cần kết nối thật, chỉ để xác định interface đang ra mạng
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def get_wan_ip():
    """Lấy địa chỉ IP WAN bằng API bên ngoài"""
    try:
        response = requests.get('https://api.ipify.org', timeout=10)
        return response.text.strip()
    except Exception as e:
        return f"ErrorWAN:{str(e)}"

def main():
    try:
        # 1. Lấy thông tin IP
        lan_ip = get_lan_ip()
        wan_ip = get_wan_ip()
        combined_value = f"{wan_ip}:{lan_ip}"

        # 2. Kết nối Redis với User và Password
        # Lưu ý: Nếu dùng bản cũ (< Redis 6.0) chỉ có password, bạn để username=None
        r = redis.Redis(
            host=REDIS_HOST, 
            port=REDIS_PORT, 
            username=REDIS_USER,   # <--- Thêm tham số username
            password=REDIS_PASS,   # <--- Thêm tham số password
            decode_responses=True
        )

        # 3. Gửi dữ liệu lên Redis
        r.set(REDIS_KEY, combined_value)
        
        print(f"Successfully updated {REDIS_KEY} with value: {combined_value}")

    except redis.exceptions.AuthenticationError:
        print("Error: Sai Username hoặc Password Redis!")
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()