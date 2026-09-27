"""
W3 实验①：噪声 + 高斯/中值滤波对比

功能：
  1. 读一张图，分别加 高斯噪声 / 椒盐噪声
  2. 分别用 高斯滤波 / 中值滤波 处理
  3. 并排对比保存，直观看出"哪种噪声用哪种滤波"

作者：魏勺子
时间：2026-09-22
"""

import cv2
import numpy as np
import os

# ---- 路径：基于脚本自身位置定位，从任何目录运行都不会丢图 ----
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)

_default = os.path.join(HERE, "sample_mesh.png")          # 首选：塑料网格工业图（纹理丰富）
_fallback = os.path.join(HERE, "..", "week01", "hello.png") # 备选：W1 生成图

SRC = _default if os.path.exists(_default) else (
    _fallback if os.path.exists(_fallback) else input("输入图片路径: ")
)
print("输入图:", SRC)


def add_gaussian_noise(img, sigma=25):
    """高斯噪声：每个像素加 N(0, sigma) 随机量"""
    noise = np.random.normal(0, sigma, img.shape).astype(np.int16)
    noisy = img.astype(np.int16) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)


def add_salt_pepper_noise(img, prob=0.02):
    """椒盐噪声：随机把 prob 比例的像素变成 0 或 255"""
    noisy = img.copy()
    # 灰度图处理：随机白/黑点
    mask = np.random.rand(*img.shape[:2]) < prob
    salt = np.random.rand(*img.shape[:2]) < 0.5
    noisy[mask & salt] = 255
    noisy[mask & ~salt] = 0
    return noisy


def show_compare(titles, images, filename):
    """并排横向拼图并保存"""
    imgs = []
    for t, im in zip(titles, images):
        display = im
        if len(im.shape) == 2:               # 灰度转 3 通道便于拼接
            display = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        label = np.zeros_like(display)       # 顶部黑色条写标题
        cv2.putText(label, t, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.9, (0, 255, 0), 2)
        imgs.append(cv2.vconcat([label, display]))
    grid = cv2.hconcat(imgs)
    cv2.imwrite(os.path.join(OUT, filename), grid)
    print("saved:", os.path.join(OUT, filename))


def main():
    img = cv2.imread(SRC)
    if img is None:
        print("图片读失败")
        return
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    print("原图:", gray.shape)

    # 1) 高斯噪声 vs 两种滤波
    g_noisy = add_gaussian_noise(gray, sigma=25)
    g_gauss = cv2.GaussianBlur(g_noisy, (5, 5), 0)
    g_median = cv2.medianBlur(g_noisy, 5)
    show_compare(["gauss-noise", "GaussianBlur", "medianBlur"],
                 [g_noisy, g_gauss, g_median], "1_gaussian_noise_compare.jpg")

    # 2) 椒盐噪声 vs 两种滤波
    sp_noisy = add_salt_pepper_noise(gray, prob=0.02)
    sp_gauss = cv2.GaussianBlur(sp_noisy, (5, 5), 0)
    sp_median = cv2.medianBlur(sp_noisy, 5)
    show_compare(["salt-pepper", "GaussianBlur", "medianBlur"],
                 [sp_noisy, sp_gauss, sp_median], "2_saltpepper_compare.jpg")

    # 3) 直接看滤波原图效果对比（无噪声，看平滑程度）
    g1 = cv2.GaussianBlur(gray, (3, 3), 0)
    g2 = cv2.GaussianBlur(gray, (7, 7), 0)   # 核更大→更糊
    m1 = cv2.medianBlur(gray, 3)
    m2 = cv2.medianBlur(gray, 7)
    show_compare(["orig", "gauss3", "gauss7"],
                 [gray, g1, g2], "3_gauss_ksize.jpg")
    show_compare(["orig", "med3", "med7"],
                 [gray, m1, m2], "4_median_ksize.jpg")

    print("完成！看图回答笔记里的 1~2 题")


if __name__ == "__main__":
    main()
