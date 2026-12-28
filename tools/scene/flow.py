"""이웃한 두 장 사이에서 픽셀이 움직인 방향을 재서 assets/flow에 저장한다. main.js가 이걸로 사이 장면을 이어 그린다.
한 쌍 = 가로 두 칸(앞으로, 뒤로). R,G = 움직임 / 칸별 최댓값, B = 그 최댓값."""
import os, sys, glob, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/')
N, COLS, TOP = 96, 12, .25          # 칸 크기, 한 줄에 놓는 쌍의 수, B=255일 때의 움직임(그림 폭 기준). main.js와 같아야 한다
cv2.setNumThreads(1)
def load(p):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); al = a[..., 3:] / 255
    return cv2.cvtColor((a[..., :3] * al + 240 * (1 - al)).astype(np.uint8), cv2.COLOR_BGR2GRAY)
def flow(a, b):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    return cv2.GaussianBlur(d.calc(a, b, None), (0, 0), 2) / a.shape[0]
def tile(f):
    f = cv2.resize(f, (N, N), interpolation=cv2.INTER_AREA); m = max(1, min(255, int(np.ceil(np.abs(f).max() / TOP * 255)))); s = m / 255 * TOP
    q = np.clip(np.round(f / s * 127 + 128), 1, 255)
    return np.dstack([np.full((N, N), m), q[..., 1], q[..., 0]]).astype(np.uint8)   # BGR
def atlas(files, loop, out):
    im = [load(p) for p in files]; n = len(im) if loop else len(im) - 1
    big = np.full((-(-n // COLS) * N, COLS * 2 * N, 3), 128, np.uint8)
    def one(i):
        a, b = im[i], im[(i + 1) % len(im)]; y, x = i // COLS * N, i % COLS * 2 * N
        big[y:y + N, x:x + N] = tile(flow(a, b)); big[y:y + N, x + N:x + 2 * N] = tile(flow(b, a))
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, range(n)))
    os.makedirs(A + 'flow', exist_ok=True); cv2.imwrite(A + f'flow/{out}.webp', big, [cv2.IMWRITE_WEBP_QUALITY, 101]); print(out, n, os.path.getsize(A + f'flow/{out}.webp'))
if __name__ == '__main__':
    todo = sys.argv[1:] or ['scene', 'spin']
    if 'scene' in todo: atlas(sorted(glob.glob(A + 'scene/m/*.webp')), False, 'scene')
    if 'spin' in todo: atlas(sorted(glob.glob(A + 'spin/*.webp')), True, 'spin')
