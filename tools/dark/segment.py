"""기준 그림에서 인물마다 알파를 뽑는다. segment.py <그림> <birefnet.onnx> <출력 폴더>"""
import sys
import cv2, numpy as np, onnxruntime as ort

BOX = {"mage": (100, 430, 520, 920), "archer": (355, 565, 640, 900), "knight": (525, 610, 915, 945), "wolf": (1075, 685, 1345, 885), "wolf_leap": (1275, 570, 1500, 800), "ogre": (1300, 575, 1775, 905)}
img = cv2.imread(sys.argv[1])
o = ort.SessionOptions()
o.intra_op_num_threads = 10
net = ort.InferenceSession(sys.argv[2], o, providers=["CPUExecutionProvider"])
name = net.get_inputs()[0].name


def matte(bgr):
    x = cv2.resize(bgr, (1024, 1024), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    y = net.run(None, {name: x})[0][0, 0]
    y = 1 / (1 + np.exp(-y))
    return cv2.resize(y, bgr.shape[1::-1], interpolation=cv2.INTER_AREA)


for key, (x0, y0, x1, y1) in BOX.items():
    a = matte(img[y0:y1, x0:x1])
    cv2.imwrite(f"{sys.argv[3]}/{key}.png", np.dstack([img[y0:y1, x0:x1], np.uint8(a * 255)]))
