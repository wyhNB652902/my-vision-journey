# M1 逐日任务表（W1–W4 · 2026.12.28 – 2027.01.24）

> 关联主线：`README.md` M1 手写底盘 · 能力层 L1→L2
> 与 `VisionRAG_12周排期表.xlsx` 的关系：本表 W3–W4 对接其 W1–W2（YOLO 基线），W5 起直接执行该表 W3–W12。
> 每周投入：CV 约 10–12h（60%）+ CCPC 约 6h（30%）+ 机动复盘约 2h（10%）。

---

## 开工前必读：数据与环境的两个事实

1. **环境**：`vision` 环境有 OpenCV 4.10 + NumPy 1.26，但**没有 PyTorch**。机器为 RTX 5060 Laptop 8GB，Day 1 装 CUDA 版；到 [pytorch.org/get-started](https://pytorch.org/get-started/locally/) 按本机驱动选对应 CUDA wheel，命令形如 `pip install torch torchvision --index-url https://download.pytorch.org/whl/cuXXX`，装完必须验证 `torch.cuda.is_available() == True`。若 CUDA 轮子不匹配先用 CPU 版跑通管线，不要卡在装环境上超过 1 天。
2. **数据**：塑料网格目录只有 14 张无标注纹理图 + VisionPro 源码，**不能直接做监督训练**。处理方式：
   - 手写循环用 **CIFAR-10**（自动下载、10 类、适合验证训练循环是否正确）；
   - 塑料网格 14 张作为**真实样本可视化与评测集**（观察模型在真实工业纹理上的泛化，不计入训练指标）；
   - W2 周六前定案 M2 检测数据集（带标注的 NEU-DET / MVTec AD / 自建标注），不拖到 M2 才找数据。

---

## W1（12/28 周一 – 1/3 周日）：装环境 + 手写循环骨架

| 日 | 日期 | CV 主线任务（1.5–2h，周六 3h） | 当天产出 | CCPC 副线 |
|----|------|-------------------------------|----------|-----------|
| D1 | 12/28 一 | 装 CUDA PyTorch；跑 `python -c "import torch; print(torch.__version__, torch.cuda.is_available())"`；盘点塑料网格数据 | `week06/env_check.md`（环境+数据结论）+ commit | 刷题 ≥2 |
| D2 | 12/29 二 | 照 `train.py` 骨架手写：seed、argparse、CIFAR10 Dataset/DataLoader、3 层 CNN（不调 torchvision 现成模型） | `week06/train.py` 前半段可编译 | 刷题 ≥2 |
| D3 | 12/30 三 | 手写 `train_one_epoch` / `evaluate`：loss、acc、10×10 混淆矩阵；**用小样本 32 张跑 20 epoch 做过拟合自测**（acc 不到 99% 说明管线有 bug） | 过拟合自测记录 + commit | 刷题 ≥2 |
| D4 | 12/31 四 | 下载 CIFAR-10 全集，用 `--max-train 2000` 跑通 1 epoch，确认 `metrics.json` 正常写出 | `runs/smoke/metrics.json` | 刷题 ≥2 |
| D5 | 1/1 五 | 元旦轻量日：读 PyTorch 官方 DataLoader / Transforms 文档，给 `train.py` 补注释与 TODO；不追新进度 | 注释补全 commit | 刷题 ≥1 |
| D6 | 1/2 六 | **3h 整块**：CIFAR-10 子集 10000 张跑 5 epoch，画第一张 loss/acc 曲线 | `runs/subset5/metrics.json` + 曲线图 | 牛客周赛 / 错题复盘 |
| D7 | 1/3 日 | W1 周报 + 首次填写实验记录模板 + 下周计划 | `blog/week06-w1-report.md` | 周复盘 |

**W1 过关线**：`torch.cuda.is_available()` 为 True；手写循环能在 32 张小样本上过拟合；`metrics.json` 与曲线图已 push。

---

## W2（1/4 周一 – 1/10 周日）：完整基线 + 单变量消融

| 日 | 日期 | CV 主线任务 | 当天产出 | CCPC 副线 |
|----|------|-------------|----------|-----------|
| D8 | 1/4 一 | 固定基线配置：`--epochs 20 --batch-size 64 --lr 1e-3 --no-aug`，写入 `week06/configs/baseline.json` | 基线配置 commit | 刷题 ≥2 |
| D9 | 1/5 二 | 跑基线 20 epoch，保存最佳权重与完整指标 | `runs/baseline/metrics.json` + `best.pt` | 刷题 ≥2 |
| D10 | 1/6 三 | **消融 1**：只改 `--lr 1e-4`，其余全不动，同 epoch 重跑 | `runs/lr_1e-4/metrics.json` | 刷题 ≥2 |
| D11 | 1/7 四 | **消融 2**：只改 `--aug`（开 RandomCrop+Flip），回到基线 lr，重跑 | `runs/aug_on/metrics.json` | 刷题 ≥2 |
| D12 | 1/8 五 | 三组结果并成对照表，写清「哪个变量带来多少 acc 变化、为什么」 | `week06/experiments.md` 首版 + 博客草稿 | 刷题 ≥2 |
| D13 | 1/9 六 | **3h 整块**：抽 20 张验证集错例逐张归类（模糊/尺度/相似类/标注噪声）；**定案 M2 工业缺陷数据集**并写进 `week06/data_decision.md` | 错误样本图集 + 数据集定案 | 周赛 / 复盘 |
| D14 | 1/10 日 | W2 周报 + 发布消融博客 | `blog/week06-w2-report.md` | 周复盘 |

**W2 过关线**：≥3 组单变量对照表；能口头解释每组涨点/掉点原因；M2 数据集定案。

---

## W3（1/11 周一 – 1/17 周日）：接 VisionRAG W1–W2，起 YOLO 基线

| 日 | 日期 | CV 主线任务 | 当天产出 | CCPC 副线 |
|----|------|-------------|----------|-----------|
| D15 | 1/11 一 | 装 `ultralytics`；按 W2 定案数据集整理 YOLO 格式（`data.yaml` + train/val 划分） | `data.yaml` + 划分脚本 | 刷题 ≥2 |
| D16 | 1/12 二 | 训练 `YOLOv8n`（或 v11-n）基线，记录 **mAP50 与单图耗时**（VisionRAG W1 要求） | `runs/yolo_baseline/metrics.json` | 刷题 ≥2 |
| D17 | 1/13 三 | 保存 FP32 基线权重作后续量化对比；用塑料网格 14 张真实图做推理可视化（只看泛化，不硬凑指标） | FP32 权重 + 可视化图集 | 刷题 ≥2 |
| D18 | 1/14 四 | **手写 IoU**（不调库），与 ultralytics 输出对拍验证，误差说明 | `week06/iou_from_scratch.py` | 刷题 ≥2 |
| D19 | 1/15 五 | 手写 mAP50 简化计算或逐项核对 mAP 流程，写清 TP/FP/置信度排序 | `week06/notes_iou_map.md` | 刷题 ≥2 |
| D20 | 1/16 六 | **3h 整块**：YOLO 消融 1（只改 `imgsz` 或只改 `epochs`），记录 mAP50 与单图耗时变化 | 第 4 组对照实验 | 周赛 / 复盘 |
| D21 | 1/17 日 | W3 周报 + 博客 | `blog/week06-w3-report.md` | 周复盘 |

**W3 过关线**：YOLO 基线 mAP50 与单图耗时有记录；FP32 权重已存档；手写 IoU 与库输出对拍一致。

---

## W4（1/18 周一 – 1/24 周日）：消融收口 + M1 验收

| 日 | 日期 | CV 主线任务 | 当天产出 | CCPC 副线 |
|----|------|-------------|----------|-----------|
| D22 | 1/18 一 | YOLO 消融 2（只改数据增强或只改 `lr0`），保持单变量 | 第 5 组对照实验 | 刷题 ≥2 |
| D23 | 1/19 二 | 汇总手写循环 3 组 + YOLO 2 组全部对照表，统一格式进 `experiments.md` | 完整实验对照表 | 刷题 ≥2 |
| D24 | 1/20 三 | 错误样本图集整理：按标注/尺度/遮挡/后处理四类归档，≥20 张 | `week06/error_gallery/` | 刷题 ≥2 |
| D25 | 1/21 四 | 整理仓库目录、补 README、清理临时大文件（权重不进 git） | 仓库整理 commit | 刷题 ≥2 |
| D26 | 1/22 五 | 逐条对照 M1 过关线做自查，写 M2 启动清单 | `week06/M1_checklist.md` | 刷题 ≥2 |
| D27 | 1/23 六 | **3h 整块**：缓冲补漏（只补动手作业、不补理论）+ M2 第一周预处理预热 | 缓冲 commit | 周赛 / 复盘 |
| D28 | 1/24 日 | M1 阶段总结博客 + 确认 M2/W5 起按 VisionRAG 表执行 | `blog/week06-m1-summary.md` | 周复盘 |

**M1 总验收（四条全过才进 M2）**：
1. `train.py` 为手写训练循环，无 `Trainer` / `Lightning` 等高层封装；
2. ≥5 组单变量对照实验，每组写清「改了什么、涨/掉多少、为什么」；
3. YOLO 基线 mAP50 + 单图耗时有记录，FP32 权重已保存；
4. ≥20 张错误样本按四类归档，且每周 commit + 周报无断档。

---

## 实验记录模板（每次实验追加一行）

| 实验ID | 唯一变量 | 基线值 | 新值 | 核心指标 | 变化 | 结论 / 归因 | commit |
|--------|----------|--------|------|----------|------|-------------|--------|
| E01 | 无（基线） | — | — | acc / mAP50 | — | 基线 | `xxxxxxx` |
| E02 | learning rate | 1e-3 | 1e-4 | acc | +x.x% | 收敛更慢/更稳，原因… | `xxxxxxx` |

## 降级规则（沿用开篇博客弹性原则）

- **考试周 / CCPC 冲刺周**：CV 只保最低下限 = 1 个 commit + 1 张实验对照表 + 1 篇周报，实验可跳过，不顺延补课。
- **单变量纪律**：任何一次实验只改一个变量；若同时改了两项，结果作废重跑。
- **卡关 > 2 天**：立刻降难度或切支路（先跑通最小样本过拟合），不硬耗。
