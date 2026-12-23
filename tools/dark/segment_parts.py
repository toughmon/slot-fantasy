"""작은 화면 요소(슬롯 검, 동전, 보석 등)의 알파를 뽑는다. segment_parts.py <그림> <birefnet.onnx> <출력 폴더>"""
import sys
import cv2, numpy as np, onnxruntime as ort

BOX = {"sword": (838, 132, 916, 334), "coin": (28, 14, 94, 78), "stone": (32, 78, 84, 140), "gem_full": (850, 332, 902, 398), "gem_empty": (984, 338, 1028, 392), "bar_sword": (1118, 56, 1170, 126)}
img = cv2.imread(sys.argv[1])
o = ort.SessionOptions(); o.intra_op_num_threads = 8
net = ort.InferenceSession(sys.argv[2], o, providers=["CPUExecutionProvider"])
for key, (x0, y0, x1, y1) in BOX.items():
    c = cv2.resize(img[y0:y1, x0:x1], None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    side = max(c.shape[:2]) + 40
    t, l = (side - c.shape[0]) // 2, (side - c.shape[1]) // 2
    sq = cv2.copyMakeBorder(c, t, side - c.shape[0] - t, l, side - c.shape[1] - l, cv2.BORDER_REPLICATE)
    x = (cv2.resize(sq, (1024, 1024))[..., ::-1].astype(np.float32) / 255 - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    y = 1 / (1 + np.exp(-net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]))
    a = cv2.resize(y, (side, side), interpolation=cv2.INTER_AREA)[t:t + c.shape[0], l:l + c.shape[1]]
    cv2.imwrite(f"{sys.argv[3]}/{key}.png", np.dstack([c, np.uint8(a * 255)]))
