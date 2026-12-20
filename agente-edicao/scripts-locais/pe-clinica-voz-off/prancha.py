"""Prancha horizontal de imagens: prancha.py saida.jpg img1 img2 ..."""
import subprocess, sys
out, imgs = sys.argv[1], sys.argv[2:]
args, f = [], ""
for i, p in enumerate(imgs):
    args += ["-i", p]
    f += f"[{i}:v]scale=300:533:force_original_aspect_ratio=decrease,pad=300:533:(ow-iw)/2:(oh-ih)/2[v{i}];"
f += "".join(f"[v{i}]" for i in range(len(imgs))) + f"hstack={len(imgs)}"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f, "-frames:v", "1", out], check=True)
