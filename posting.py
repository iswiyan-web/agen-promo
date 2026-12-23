import os, sys, time
import requests

API = "https://graph.instagram.com/v26.0"
TOKEN = os.environ["IG_TOKEN"]
USER = os.environ["IG_USER_ID"]


def panggil(metode, path, **param):
    r = requests.request(metode, f"{API}/{path}",
                         params={**param, "access_token": TOKEN}, timeout=60)
    if not r.ok:
        sys.exit(f"Error Instagram: {r.text}")
    return r.json()


with open("caption.txt", encoding="utf-8") as f:
    caption = f.read()

wadah = panggil("POST", f"{USER}/media", media_type="REELS",
                video_url=os.environ["VIDEO_URL"], caption=caption)["id"]

for _ in range(30):  # tunggu maksimal 5 menit
    status = panggil("GET", wadah, fields="status_code")["status_code"]
    if status == "FINISHED":
        break
    if status in ("ERROR", "EXPIRED"):
        sys.exit(f"Video ditolak: {status}")
    time.sleep(10)
else:
    sys.exit("Video terlalu lama diproses")

panggil("POST", f"{USER}/media_publish", creation_id=wadah)
print("Reels berhasil diposting")
