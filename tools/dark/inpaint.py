"""LaMa로 가린 곳을 채운다. inpaint.py <그림> <마스크> <big-lama.pt> <출력>"""
import sys
import cv2, numpy as np, torch

img, mask = cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2], 0)
h, w = mask.shape
H, W = (h + 7) // 8 * 8, (w + 7) // 8 * 8
pad = lambda a: np.pad(a, ((0, H - h), (0, W - w)) + ((0, 0),) * (a.ndim - 2), mode="symmetric")
x = torch.from_numpy(pad(img)[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
m = (torch.from_numpy(pad(mask))[None, None].float() > 127).float()
torch.set_num_threads(8)
with torch.inference_mode():
    y = torch.jit.load(sys.argv[3], map_location="cpu")(x, m)[0].permute(1, 2, 0).numpy()
cv2.imwrite(sys.argv[4], np.uint8(np.clip(y * 255, 0, 255))[:h, :w, ::-1])
