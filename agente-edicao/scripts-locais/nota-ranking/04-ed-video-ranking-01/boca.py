"""Mede a abertura da boca quadro a quadro num trecho do OmniHuman (rosto quase parado).
Segue o nariz por correlação de modelo e mede, na caixa da boca, a fração de pixels muito escuros ou dentes."""
import cv2, numpy as np
NARIZ = (300, 300, 420, 362)   # x0,y0,x1,y1 no vídeo 720x1280, no 1º quadro
BOCA = (305, 368, 405, 414)

def abertura(video, t0=0.0, t1=None):
    cap = cv2.VideoCapture(str(video)); fps = cap.get(cv2.CAP_PROP_FPS)
    ok, f0 = cap.read(); g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
    tpl = g0[NARIZ[1]:NARIZ[3], NARIZ[0]:NARIZ[2]]
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(t0 * fps)); n = int(t0 * fps); out = []
    while True:
        ok, f = cap.read()
        if not ok or (t1 is not None and n / fps > t1):
            break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        X0, Y0 = NARIZ[0] - 80, NARIZ[1] - 80
        area = g[Y0:NARIZ[3] + 80, X0:NARIZ[2] + 80]
        r = cv2.matchTemplate(area, tpl, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
        dx, dy = loc[0] + X0 - NARIZ[0], loc[1] + Y0 - NARIZ[1]
        m = g[BOCA[1] + dy:BOCA[3] + dy, BOCA[0] + dx:BOCA[2] + dx].astype(float)
        med = np.median(m)
        val = ((m < med * 0.45) | (m > min(250, med * 1.6))).mean()
        out.append((n / fps, val, mx)); n += 1
    return out
if __name__ == '__main__':
    import sys
    for t, v, mx in abertura(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))[::3]:
        print(f'{t:5.2f} {v:.3f} {mx:.2f}')
