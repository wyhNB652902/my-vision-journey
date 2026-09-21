# W3 学习笔记：滤波与边缘检测

> 时间：9/21–9/27
> 前置：已会 OpenCV 读写图、色彩空间（week02）

---

## 一、卷积：滤波的本质

图像卷积 = 一个**核（kernel）**在图像上滑动，每个位置做一次"对应像素 × 核权重 的加权求和"。

```
原图          核(3x3)            输出
┌─────┐    ┌───────┐    ┌────────────┐
│ a b c│ ×  │ w11w12w13│ →  │ 中心像素处得 │
│ d e f│    │ w21w22w23│    │ 一个新值     │
└─────┘    └───────┘    └────────────┘
```

- 核越大 → 感受范围越大，越平滑但越糊
- **和 3B1B E7 的关联**：加权求和 = 点积。滤波就是"核"和"局部图像块"做点积

```python
import cv2
import numpy as np

# 自定义 3x3 均值核
kernel = np.ones((3,3), np.float32) / 9
blurred = cv2.filter2D(img, -1, kernel)

# 或者直接用内置函数（推荐）
blurred = cv2.blur(img, (3,3))          # 均值
```

---

## 二、高斯滤波 vs 中值滤波

### 高斯滤波 `cv2.GaussianBlur`
- 核权重符合**高斯分布**（中间大、四周小）
- 作用：平滑，去**高斯噪声**（传感器噪声）
- API：`cv2.GaussianBlur(img, (ksize,ksize), sigmaX)`
  - ksize 一般取奇数，如 3,5,7
  - sigmaX 为 0 时自动根据核大小算

```python
gauss = cv2.GaussianBlur(img, (5,5), 0)
```

### 中值滤波 `cv2.medianBlur`
- 取窗口内像素的**中位数**当输出
- 作用：专克**椒盐噪声**（黑白随机点，孤立异常值）
- 因为中位数对异常值免疫（几个白点/黑点不影响中点）

```python
median = cv2.medianBlur(img, 5)  # 参数是窗口边长，奇数
```

### 快速记忆
| 噪声类型 | 长得像 | 用什么 |
|----------|--------|--------|
| 高斯噪声 | 整体颗粒感 | 高斯滤波 |
| 椒盐噪声 | 随机黑白点 | 中值滤波 |

---

## 三、Sobel 梯度算子（找"变化大"的地方）

边缘 = 灰度变化剧烈的地方 = **梯度大**的地方。

Sobel 用两个核分别求 X 方向、Y 方向的梯度：

```python
grad_x = cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=3)  # X 方向
grad_y = cv2.Sobel(img, cv2.CV_64F, 0, 1, ksize=3)  # Y 方向

# 梯度幅度（边缘强弱）
mag = np.sqrt(grad_x**2 + grad_y**2)

# 或直接用 convertScaleAbs 处理负值
abs_x = cv2.convertScaleAbs(grad_x)
```

- 用 `CV_64F` 保留负梯度，别用默认 `CV_8U`（会截断负数 → 丢一半方向信息）
- `ksize` 核越大，检测到的边缘越粗

---

## 四、Canny 边缘检测（本周核心）

### 完整流程（4 步）

```
原始图
  → ① 高斯模糊降噪
  → ② Sobel 求梯度（幅度+方向）
  → ③ 非极大值抑制 NMS（把宽边细化成 1 像素）
  → ④ 双阈值 + 滞后连接（high 阈值起边，low 阈值连边）
  → 输出：单像素边缘
```

```python
edges = cv2.Canny(img_blur, threshold1=50, threshold2=150)
# 等价：cv2.Canny(gray, minVal, maxVal)
```

### 双阈值规律（本周实验课题，自己要亲手测出来）

| 参数 | 作用 | 调大 | 调小 |
|------|------|------|------|
| minVal (threshold1) | 低于它的梯度不视为边 | 漏掉弱边（边断裂） | 噪声被当成边 |
| maxVal (threshold2) | 高于它的强边缘确定保留 | 更挑 | 更多边 |
| 经验 | maxVal ≈ 2~3 × minVal | | |

---

## 五、实验问题清单（跑实验时边跑边回答）

1. 高斯 ksize 从 3→7，边缘为什么变少/变糊？
2. 中值滤波对大颗粒椒盐噪声，ksize 要多大才干净？
3. Sobel ksize=5 和 ksize=3 的边缘粗细差异？
4. Canny:minVal=30 vs 100，图里哪类边缘消失了？
5. Canny: maxVal 从 2×minVal 调到 1.5×minVal，边多了还是少了？

---

## 六、3B1B E7–E10 打卡

- [ ] E7 点积与对偶性（15min）
- [ ] E8 叉积（15min）
- [ ] E9 叉积的线性变换视角（15min）
- [ ] E10 基变换（15min）

---

## 七、本周产出留痕

- [ ] filter_compare.py 输出的对比图（3 张）
- [ ] canny_experiment.py 参数扫描结果
- [ ] canny_notes.md 实验规律总结
- [ ] 远程仓库 push
