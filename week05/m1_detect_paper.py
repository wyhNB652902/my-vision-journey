"""
W5 M1：检测纸张四个角点，画出绿框

用法：
  1. 手机拍几张 A4 纸照片，放进 week05/input/
  2. python week05/m1_detect_paper.py
  3. 结果存到 week05/output/m1/，看哪些图框对了

技术链：灰度 → 高斯降噪 → Canny 边缘 → 形态学闭运算 → 找最大四边形轮廓
"""
import cv2
import numpy as np
import os
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
IN_DIR = os.path.join(HERE, "input")
OUT_DIR = os.path.join(HERE, "output", "m1")
os.makedirs(IN_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


def detect_paper(img):
    """返回 (画框后的图, 四角点 or None)"""
    orig = img.copy()
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # 边缘检测（W3 学的参数）
    edges = cv2.Canny(blur, 50, 150)

    # 形态学闭运算：把断开的边缘连起来
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

    # 找轮廓，按面积从大到小
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return orig, None
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]

    for c in contours:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:                      # 第一个四边形 = 纸张
            cv2.drawContours(orig, [approx], -1, (0, 255, 0), 3)
            return orig, approx.reshape(4, 2)
    return orig, None


def main():
    imgs = sorted(glob.glob(os.path.join(IN_DIR, "*.jpg"))
                  + glob.glob(os.path.join(IN_DIR, "*.jpeg"))
                  + glob.glob(os.path.join(IN_DIR, "*.png")))
    if not imgs:
        print(f"把 A4 照片放进 {IN_DIR} 再跑")
        return

    for p in imgs:
        name = os.path.basename(p)
        img = cv2.imread(p)
        if img is None:
            print(f"[skip] {name} 读不了")
            continue

        # 手机原图太大，缩到 800 宽方便显示和处理
        scale = 800 / img.shape[1]
        img = cv2.resize(img, None, fx=scale, fy=scale)

        marked, pts = detect_paper(img)
        out = os.path.join(OUT_DIR, f"m1_{name}")
        cv2.imwrite(out, marked)
        if pts is not None:
            print(f"[OK]   {name} -> 找到纸张，角点 {pts.tolist()}")
        else:
            print(f"[FAIL] {name} -> 没找到四边形（边缘太断/背景太乱）")

    print(f"\n结果在 {OUT_DIR}，打开看看哪些框对了")


if __name__ == "__main__":
    main()
