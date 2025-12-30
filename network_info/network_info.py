import redis
import requests
import socket
import sys
import os
from dotenv import load_dotenv

# Load các biến môi trường từ file .env
load_dotenv()

# Đọc cấu hình từ môi trường
REDIS_HOST = os.getenv('REDIS_HOST')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379)) # Chuyển port sang kiểu int
REDIS_USER = os.getenv('REDIS_USER')
REDIS_PASS = os.getenv('REDIS_PASS')
REDIS_KEY = os.getenv('REDIS_KEY')

def get_lan_ip():
    """Lấy địa chỉ IP Local (LAN)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def get_wan_ip():
    """Lấy địa chỉ IP WAN"""
    try:
        response = requests.get('https://api.ipify.org', timeout=10)
        return response.text.strip()
    except Exception as e:
        return f"ErrorWAN:{str(e)}"

def main():
    # Kiểm tra xem các biến quan trọng có tồn tại không
    if not all([REDIS_HOST, REDIS_PASS, REDIS_KEY]):
        print("Error: Thiếu cấu hình trong file .env!")
        sys.exit(1)

    try:
        # 1. Lấy thông tin IP
        lan_ip = get_lan_ip()
        wan_ip = get_wan_ip()
        combined_value = f"{wan_ip}:{lan_ip}"

        # 2. Kết nối Redis
        r = redis.Redis(
            host=REDIS_HOST, 
            port=REDIS_PORT, 
            username=REDIS_USER,
            password=REDIS_PASS,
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