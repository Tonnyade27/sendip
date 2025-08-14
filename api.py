import socket
import requests
import os
import psutil
import getpass

API_URL = "https://monitoringip.vercel.app/api/devicedata"

def get_local_ip():
    for _, addrs in psutil.net_if_addrs().items():
        for addr in addrs:
            if addr.family == socket.AF_INET:
                ip = addr.address
                if not ip.startswith("127.") and not ip.startswith("169.254."):
                    return ip
    return "N/A"

def collect_and_send_device_info(api_url):
    hostname = socket.gethostname()
    
    # Ambil username dengan cara aman untuk systemd
    try:
        username = getpass.getuser()
    except Exception:
        username = os.environ.get("USER", "N/A")

    ip_address = get_local_ip()

    if not username or username == "N/A" or ip_address == "N/A":
        print("[✘] Data tidak lengkap, tidak mengirim ke API.")
        print(f"unit=raspi, user={username}, hostname={hostname}, ip={ip_address}")
        return

    payload = {
        "unit": "raspi",
        "user": username,
        "hostname": hostname,
        "ip": ip_address
    }

    try:
        resp = requests.post(api_url, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
        if 200 <= resp.status_code < 300:
            print(f"[✔] Berhasil kirim data. Status: {resp.status_code}")
        else:
            print(f"[✘] Gagal kirim data. Status: {resp.status_code}, Respon: {resp.text}")
    except requests.RequestException as e:
        print(f"[✘] Error kirim data: {e}")

if __name__ == "__main__":
    print("Mengirim informasi perangkat...")
    collect_and_send_device_info(API_URL)
