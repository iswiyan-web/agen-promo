import json, os, subprocess, textwrap
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageFont, ImageOps

wib = timezone(timedelta(hours=7))
with open("produk.json", encoding="utf-8") as f:
    daftar = json.load(f)
p = daftar[datetime.now(wib).toordinal() % len(daftar)]  # bergiliran tiap hari

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def slide(nomor, teks):
    img = Image.new("RGB", (1080, 1920), "#14213d")
    if p.get("gambar") and os.path.exists(p["gambar"]):
        foto = ImageOps.contain(Image.open(p["gambar"]).convert("RGB"), (900, 800))
        img.paste(foto, ((1080 - foto.width) // 2, 220))
    ImageDraw.Draw(img).multiline_text(
        (540, 1350), textwrap.fill(teks, 22), font=ImageFont.truetype(FONT, 64),
        fill="white", anchor="mm", align="center", spacing=20)
    img.save(f"slide{nomor}.png")


slide(1, p["nama"])
slide(2, p["manfaat"])
slide(3, f"Hanya {p['harga']}. Cek link di bio!")

os.makedirs("public", exist_ok=True)
perintah = ["ffmpeg", "-y", "-loglevel", "error"]
for n in (1, 2, 3):
    perintah += ["-loop", "1", "-framerate", "30", "-t", "5", "-i", f"slide{n}.png"]
perintah += [
    "-f", "lavfi", "-t", "15", "-i", "anullsrc=r=44100:cl=stereo",
    "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv420p[v]",
    "-map", "[v]", "-map", "3:a", "-c:v", "libx264", "-c:a", "aac",
    "-shortest", "-movflags", "+faststart", "public/video.mp4",
]
subprocess.run(perintah, check=True)

try:
    from google import genai

    caption = genai.Client().models.generate_content(
        model="gemini-3.8-flash",
        contents=(
            "Tulis caption Instagram singkat berbahasa Indonesia dengan 5 hashtag. "
            "Akhiri dengan ajakan cek link di bio. Jangan mengarang diskon, testimoni, "
            f"atau klaim di luar data ini: {json.dumps(p, ensure_ascii=False)}"
        ),
    ).text
except Exception as e:
    print("Gemini gagal, pakai caption cadangan:", e)
    caption = None

caption = caption or f"{p['nama']} - {p['manfaat']}. Cek link di bio!"
with open("caption.txt", "w", encoding="utf-8") as f:
    f.write(caption)
print(caption)
