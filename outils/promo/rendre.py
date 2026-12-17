import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent
FFMPEG = "D:/ServOMorph/ffmpeg/bin/ffmpeg.exe"


def main() -> None:
    cible = sys.argv[1] if len(sys.argv) > 1 else "apercu"
    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        page = navigateur.new_page(viewport={"width": 1080, "height": 1920})
        page.goto((ICI / "clip.html").as_uri())
        page.wait_for_function("window.PRET === true")
        print("images manquantes :", page.evaluate("MANQUANTES"))
        total = round(page.evaluate("DUREE") * 30)
        if cible == "apercu":
            (ICI / "travail").mkdir(exist_ok=True)
            for n in [int(x) for x in sys.argv[2:]]:
                page.evaluate("rendre", n)
                page.screenshot(path=str(ICI / "travail" / f"image_{n:04d}.jpg"), type="jpeg", quality=70)
            print(total, "images au total")
        else:
            sortie = Path(cible)
            sortie.parent.mkdir(parents=True, exist_ok=True)
            commande = [FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30", "-c:v", "mjpeg", "-i", "-"]
            if len(sys.argv) > 2:
                commande += ["-i", sys.argv[2], "-c:a", "aac", "-b:a", "192k", "-shortest"]
            commande += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(sortie)]
            ffmpeg = subprocess.Popen(commande, stdin=subprocess.PIPE)
            for n in range(total):
                page.evaluate("rendre", n)
                ffmpeg.stdin.write(page.screenshot(type="jpeg", quality=95))
            ffmpeg.stdin.close()
            print("code ffmpeg", ffmpeg.wait(), total, "images")
        navigateur.close()


if __name__ == "__main__":
    main()
