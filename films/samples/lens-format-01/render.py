"""python render.py stills out.png t1 t2 ...  |  python render.py part k n out.mp4  |  frames are deterministic, so parts can run side by side"""
import sys, subprocess, time
import numpy as np, cv2
cv2.setNumThreads(1)
import film as M
if sys.argv[1] == "stills":
    ts = [float(x) for x in sys.argv[3:]]; T = [cv2.resize(M.render_frame(t), (960, 540), interpolation=cv2.INTER_AREA) for t in ts]
    while len(T) % 2: T.append(T[0] * 0)
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)])[..., ::-1])
else:
    k, n = int(sys.argv[2]), int(sys.argv[3]); N = int(round(M.DUR * 30)); a, b = N * k // n, N * (k + 1) // n
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "1", "-preset", "medium", "-crf", "20",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sys.argv[4]], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(M.render_frame(i / 30, i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
