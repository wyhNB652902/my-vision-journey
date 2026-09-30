# W5 项目：文档扫描仪（手机拍 A4 → 自动矫正 → 扫描件效果）

> 关联大计划：阶段①地基期 · OpenCV 三项目第 1 个
> 时间：10/5 – 10/11（国庆回来后第一周）
> 前置：滤波（W3）、边缘检测 Canny（W3）、形态学（W4 预习）

---

## 一、这个项目干什么（最终效果）

**输入**：手机随便拍一张 A4 纸照片（歪的、有背景、有阴影）
**输出**：一张端正的、黑白清晰的"扫描件"效果图

```
手机照片（歪、暗、有背景）  →  自动找到纸张四边  →  拉正  →  变黑白扫描件
```

**为什么值得做**：这是 OpenCV 最经典的入门项目，把你学过的**滤波、边缘、形态学、轮廓、透视变换**全串起来，做出来的东西能拿着给人看。

---

## 二、技术路线（6 步，全是学过的）

```
原始照片
  → ① 灰度 + 高斯降噪        （W2 色彩空间 + W3 滤波）
  → ② Canny 边缘检测         （W3 学的）
  → ③ 形态学闭运算           （W4 预习，把断开的边缘连起来）
  → ④ 找轮廓，取最大四边形    （findContours，新学 1 个函数）
  → ⑤ 透视变换拉正           （getPerspectiveTransform，新学 2 个函数）
  → ⑥ 自适应阈值变黑白       （adaptiveThreshold，新学 1 个函数）
  → 输出扫描件
```

**要新学的函数只有 4 个**，其他全是前几周的积累——这就是项目的意义：**把学过的零件组装成机器**。

---

## 三、里程碑拆解（一周一个，看得见进度）

| 里程碑 | 目标 | 产出 |
|--------|------|------|
| **M1** | 检测出纸张四个角点，画框显示 | 一张带绿框的照片 |
| **M2** | 透视矫正，输出端正的纸张正视图 | 拉正后的图 |
| **M3** | 自适应阈值，变黑白"扫描件" | 最终效果图 |
| **M4** | 封装成命令行脚本 `scanner.py`，拍图即出结果 | 可调用的工具 |

**每天只推一步**，不追求完美。M1 卡住就先手动标四个点跑通 M2-M3，回头再补 M1（先通后优）。

---

## 四、核心代码骨架（先给你，照着填）

```python
import cv2
import numpy as np

img = cv2.imread("paper.jpg")
orig = img.copy()

# ① 灰度 + 降噪
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 0)

# ② 边缘
edges = cv2.Canny(blur, 50, 150)          # W3 学的参数

# ③ 形态学连接断边
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

# ④ 找最大四边形轮廓
contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
paper = None
for c in contours:
    peri = cv2.arcLength(c, True)
    approx = cv2.approxPolyDP(c, 0.02 * peri, True)
    if len(approx) == 4:                    # 找到四边形
        paper = approx
        break

# ⑤ 透视变换（把四个角点拉到矩形）
def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0], rect[2] = pts[np.argmin(s)], pts[np.argmax(s)]   # 左上、右下
    d = np.diff(pts, axis=1)
    rect[1], rect[3] = pts[np.argmin(d)], pts[np.argmax(d)]   # 右上、左下
    return rect

pts = order_points(paper.reshape(4, 2))
(tl, tr, br, bl) = pts
w = int(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl)))
h = int(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl)))
dst = np.array([[0,0],[w-1,0],[w-1,h-1],[0,h-1]], dtype="float32")
M = cv2.getPerspectiveTransform(pts, dst)
warped = cv2.warpPerspective(orig, M, (w, h))

# ⑥ 自适应阈值 → 扫描件效果
wgray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
scan = cv2.adaptiveThreshold(wgray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                              cv2.THRESH_BINARY, 11, 2)

cv2.imwrite("scan_result.jpg", scan)
```

**你的任务**：看懂每一行在干嘛，把 M1-M4 逐段调通，不是抄一遍就完事。

---

## 五、素材准备

- 自己用手机拍 3-5 张 A4 纸照片（不同角度、不同光线、有无背景），存 `week05/input/`
- 故意拍几张**难的**（纸张部分被遮挡、光照不均）——工程真实感来自处理烂图

---

## 六、验收标准（W5 结束时的检查点）

- [ ] 拍一张 A4 照片，运行 `scanner.py`，输出端正的扫描件
- [ ] 对 5 张不同照片成功率 ≥ 3 张（不用 100%，真实项目就这样）
- [ ] 写 `week05/notes.md`：哪一步最容易失败？为什么？（这是博客素材）
- [ ] 发博客或留痕：这是你的**第一个能拿出手的视觉项目**

---

## 七、一句话

**别再觉得视觉没提升——把这个做出来，你就有了第一个能演示给人看的作品。刷题是练内功，项目是亮剑。**
