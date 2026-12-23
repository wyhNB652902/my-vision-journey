"""M1 手写 PyTorch 训练循环骨架（CIFAR-10 分类基线）

纪律：不调用 Trainer / Lightning / timm 等高层封装，DataLoader、训练循环、
验证循环与混淆矩阵全部手写，用来建立 L1→L2 的"能解释每一次涨点"能力。

用法示例：
    python week06/train.py --epochs 20 --batch-size 64 --lr 1e-3 --out runs/baseline
    python week06/train.py --epochs 20 --batch-size 64 --lr 1e-4 --out runs/lr_1e-4
    python week06/train.py --epochs 20 --batch-size 64 --lr 1e-3 --aug --out runs/aug_on
    python week06/train.py --max-train 32 --epochs 20 --out runs/overfit_test   # 过拟合自测

TODO（按 M1 逐日任务表逐项填，不要一次全填）：
    D2: 补全数据增强分支与模型结构说明
    D3: 核对混淆矩阵行列方向（行=真实类别，列=预测类别）
    D8: 把基线参数固化到 configs/baseline.json
    D13: 增加错误样本保存函数，输出错例图片路径清单
"""

import argparse
import json
import os
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms


def set_seed(seed: int = 42) -> None:
    """固定随机种子，保证单变量消融实验可复现。"""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def build_transforms(use_aug: bool):
    """TODO D2: 补齐 CIFAR-10 的 normalize 均值/方差，并理解每个增强的影响。"""
    if use_aug:
        train_tf = transforms.Compose([
            transforms.RandomCrop(32, padding=4),
            transforms.RandomHorizontalFlip(),
            transforms.ToTensor(),
            transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)),
        ])
    else:
        train_tf = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)),
        ])
    val_tf = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616)),
    ])
    return train_tf, val_tf


class SmallCNN(nn.Module):
    """三层卷积 + 两层全连接，参数量小，CPU 也能快速验证管线。"""

    def __init__(self, num_classes: int = 10):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(128 * 4 * 4, 256)
        self.fc2 = nn.Linear(256, num_classes)

    def forward(self, x):
        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))
        x = self.pool(F.relu(self.bn3(self.conv3(x))))
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        return self.fc2(x)


def train_one_epoch(model, loader, criterion, optimizer, device):
    """手写训练循环：清零梯度 → 前向 → 计算损失 → 反向 → 更新参数。"""
    model.train()
    total_loss, total_correct, total_n = 0.0, 0, 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad(set_to_none=True)
        logits = model(images)
        loss = criterion(logits, labels)
        loss.backward()
        optimizer.step()

        batch_size = labels.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (logits.argmax(dim=1) == labels).sum().item()
        total_n += batch_size
    return total_loss / total_n, total_correct / total_n


@torch.no_grad()
def evaluate(model, loader, criterion, device, num_classes: int = 10):
    """手写验证循环，同时输出 10×10 混淆矩阵（行=真实类，列=预测类）。"""
    model.eval()
    total_loss, total_correct, total_n = 0.0, 0, 0
    confusion = torch.zeros(num_classes, num_classes, dtype=torch.int64)
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        logits = model(images)
        loss = criterion(logits, labels)
        preds = logits.argmax(dim=1)

        batch_size = labels.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (preds == labels).sum().item()
        total_n += batch_size
        for true_label, pred_label in zip(labels.cpu(), preds.cpu()):
            confusion[true_label.item(), pred_label.item()] += 1
    return (
        total_loss / total_n,
        total_correct / total_n,
        confusion.tolist(),
    )


def main():
    parser = argparse.ArgumentParser(description="M1 手写 PyTorch 训练循环")
    parser.add_argument("--data", default="./data", help="数据集下载目录")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--aug", action="store_true", help="开启训练数据增强（单变量消融用）")
    parser.add_argument("--max-train", type=int, default=0, help="限制训练样本数，0 表示全集")
    parser.add_argument("--out", default="runs/baseline", help="指标与权重输出目录")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device={device} | epochs={args.epochs} bs={args.batch_size} lr={args.lr} aug={args.aug}")

    train_tf, val_tf = build_transforms(args.aug)
    train_set = datasets.CIFAR10(args.data, train=True, download=True, transform=train_tf)
    val_set = datasets.CIFAR10(args.data, train=False, download=True, transform=val_tf)
    if args.max_train > 0:
        train_set = Subset(train_set, range(min(args.max_train, len(train_set))))

    train_loader = DataLoader(train_set, batch_size=args.batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_set, batch_size=args.batch_size, shuffle=False, num_workers=2)

    model = SmallCNN(num_classes=10).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    history = []
    best_acc = 0.0

    for epoch in range(1, args.epochs + 1):
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer, device)
        val_loss, val_acc, confusion = evaluate(model, val_loader, criterion, device)
        row = {
            "epoch": epoch,
            "train_loss": round(train_loss, 6),
            "train_acc": round(train_acc, 6),
            "val_loss": round(val_loss, 6),
            "val_acc": round(val_acc, 6),
        }
        history.append(row)
        print(f"epoch {epoch:02d}/{args.epochs} | train {train_loss:.4f}/{train_acc:.4f} | val {val_loss:.4f}/{val_acc:.4f}")

        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), out_dir / "best.pt")

    summary = {
        "config": vars(args),
        "device": str(device),
        "best_val_acc": round(best_acc, 6),
        "history": history,
        "confusion_matrix_last": confusion,
    }
    with open(out_dir / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"saved -> {out_dir / 'metrics.json'} | best_val_acc={best_acc:.4f}")


if __name__ == "__main__":
    main()
