"""
W3 实验②【核心产出】：Canny 双阈值参数实验

功能：
  1. 读一张图 → 灰度 → 做一次高斯滤波（模拟 Canny 内部第①步）
  2. 固定图片，扫描 minVal / maxVal，并排展示对比
  3. 保存参数扫描图（博客/GitHub 素材）
  4. 打印一组"经典参数组合"的说明

作者：魏勺子
时间：2026-09-24
"""

import cv2
import numpy as np
import os

# ---- 路径：基于脚本自身位置定位，从任何目录运行都不会丢图 ----
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)

_default = os.path.join(HERE, "sample_mesh.png")           # 首选：塑料网格工业图
_fallback = os.path.join(HERE, "..", "week01", "hello.png")  # 备选：W1 生成图

SRC = _default if os.path.exists(_default) else (
    _fallback if os.path.exists(_fallback) else input("输入图片路径: ")
)
print("输入图:", SRC)


def make_canny_grid(gray_blur, min_vals, max_vals, filename):
    """把 minVal 行 x maxVal 列的 Canny 结果拼成网格保存"""
    rows = []
    for mval in min_vals:
        row = []
        for xval in max_vals:
            edges = cv2.Canny(gray_blur, mval, xval)
            edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
            # 顶部写参数
            label = np.zeros((34, edges_bgr.shape[1], 3), np.uint8)
            cv2.putText(label, f"min={mval} max={xval}", (8, 24),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 220, 0), 2)
            row.append(cv2.vconcat([label, edges_bgr]))
        rows.append(cv2.hconcat(row))
    grid = cv2.vconcat(rows)
    cv2.imwrite(os.path.join(OUT, filename), grid)
    print("saved:", os.path.join(OUT, filename))
    return grid


def main():
    img = cv2.imread(SRC)
    if img is None:
        print("图片读失败")
        return

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    print("原图尺寸:", gray.shape)

    # Canny 前先高斯降噪（Canny 官方流程第①步，我们手动做，便于复现）
    gray_blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # 1) 固定 maxVal，扫 minVal（观察 minVal 的影响）
    make_canny_grid(gray_blur,
                    min_vals=[20, 40, 60, 80, 100],
                    max_vals=[150],
                    filename="canny_scan_minval.jpg")

    # 2) 固定 minVal，扫 maxVal（观察 maxVal 的影响）
    make_canny_grid(gray_blur,
                    min_vals=[50],
                    max_vals=[100, 150, 200, 250],
                    filename="canny_scan_maxval.jpg")

    # 3) 经典组合扫描（maxVal = 1x / 2x / 3x minVal）
    make_canny_grid(gray_blur,
                    min_vals=[30, 50, 70],
                    max_vals=[60, 150, 210],
                    filename="canny_classic_grid.jpg")

    # 4) 推荐参数输出一组独立对比图（原图 + 边缘）
    for (mn, mx) in [(50, 150), (30, 90)]:
        edges = cv2.Canny(gray_blur, mn, mx)
        cv2.imwrite(os.path.join(OUT, f"canny_{mn}_{mx}.jpg"), edges)
        print(f"min={mn} max={mx}: 边缘像素占比 {np.count_nonzero(edges)/edges.size*100:.2f}%")

    print("\n完成！依据 canny_scan_*.jpg 回答笔记 '实验问题清单' 的第 4、5 题")


if __name__ == "__main__":
    main()
