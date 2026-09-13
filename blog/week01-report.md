# W1 周报：启动周收尾，环境搭好，flag 立好

> 日期：2026-09-07 ~ 2026-09-13
> 系列：Solo 升级之路 · 每周复盘

---

## 本周目标（W1：搭环境 + 立 flag）

1. Anaconda + VSCode + OpenCV 安装
2. 注册 GitHub / Kaggle
3. 建仓库 `my-vision-journey`
4. 跑通第一段 OpenCV 代码
5. 发布开篇博客《大二，我决定独自升级》

---

## 实际完成

### ✅ 环境搭建
- VSCode 1.137
- Miniconda + `vision` 环境（Python 3.11.16 + OpenCV 4.10.0 + NumPy 1.26.4）
- Git 已配置（user.name / user.email）
- 初始 push 时遇到网络连接重置，当天网络恢复后已全部同步

### ✅ 仓库与代码
- 仓库：`my-vision-journey` → `github.com/wyhNB652902/my-vision-journey`
- `week01/hello_opencv.py` 跑通，生成 `hello.png`
- 本周共 3 个内容提交：initial + requirements + 博客 + W2 材料

### ✅ 账号
- GitHub（已有）：wyhNB652902
- Kaggle：已注册 ✅

### ✅ 算法线（保留进度，融入周常）
- 滑动窗口 + 二分查找 刷题（对应该阶段基础算法）

### ⚠️ 待办
- 开篇博客已在仓库，待发布到公开平台（博客园/掘金/知乎）

---

## 数据说话

- **代码提交**：5 commits（环境、requirements、博客、W2 材料）
- **代码行数**：week01 hello_opencv + week02 三个文件约 500+ 行
- **环境**：从零搭好，无报错跑通第一段 OpenCV

---

## 感受 / 复盘

1. **环境是最容易被低估的一步**。以前总想着"准备好再开始"，其实跑通第一行 `cv2.imread` 的瞬间，那种"我开始了"的感觉比任何规划都管用。
2. **网络问题会突然出现**。Git push 被重置不是配置错，是墙。提醒自己：遇到网络问题先去排查是不是网络本身，别在配置上瞎折腾。
3. **先把 flag 立出去**。博客写好推上去的那一刻，这事就从"我想做"变成了"我在做"。以后遇到想放弃的瞬间，回头看今天的博客。

---

## 下周计划（W2：9/14–9/20）

### 学习
- OpenCV 基础 I/O（读写图/视频流、绘图 API）
- RGB ↔ HSV 色彩空间与转换原理

### 产出
- 摄像头实时滤镜 demo（灰度 / HSV 通道分离 / 边缘检测，按键切换）
- 3B1B《线性代数的本质》E1–E6

### 材料已备好
`week02/` 目录已就位：
- `notes.md`：学习笔记框架 + 色彩范围速查表 + E1–E6 checklist
- `camera_filter.py`：实时滤镜完整代码
- `color_space_demo.py`：色彩空间转换实验 + HSV 阈值分割

---

## 一句话总结

**环境搭好、flag 立好、第一篇博客就位——Solo 升级计划正式启动。**

下周见。
