import os

import matplotlib.pyplot as plt
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from mlp import MLP


torch.manual_seed(42)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device)

transform = transforms.ToTensor()
train_set = datasets.MNIST("data", train=True, download=True, transform=transform)
test_set = datasets.MNIST("data", train=False, download=True, transform=transform)

train_loader = DataLoader(train_set, batch_size=64, shuffle=True)
test_loader = DataLoader(test_set, batch_size=64, shuffle=False)

model = MLP().to(device)
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

epochs = 5
train_losses = []
test_accs = []

for epoch in range(epochs):
    model.train()
    total_loss = 0.0

    for images, labels in train_loader:
        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()          # 清空旧梯度
        logits = model(images)         # 前向传播
        loss = criterion(logits, labels)
        loss.backward()                # 反向传播，计算梯度
        optimizer.step()               # 更新参数

        total_loss += loss.item()

    train_losses.append(total_loss / len(train_loader))

    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            labels = labels.to(device)

            logits = model(images)
            pred = logits.argmax(dim=1)
            correct += (pred == labels).sum().item()
            total += labels.size(0)

    acc = correct / total
    test_accs.append(acc)
    print(f"Epoch {epoch + 1}: loss={train_losses[-1]:.4f}, accuracy={acc:.4f}")

os.makedirs("images", exist_ok=True)
os.makedirs("results", exist_ok=True)

with open("results/mlp_metrics.csv", "w", encoding="utf-8") as f:
    f.write("epoch,train_loss,test_accuracy\n")
    for i in range(epochs):
        f.write(f"{i + 1},{train_losses[i]:.6f},{test_accs[i]:.6f}\n")

plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.plot(range(1, epochs + 1), train_losses, marker="o")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.title("MLP Training Loss")

plt.subplot(1, 2, 2)
plt.plot(range(1, epochs + 1), test_accs, marker="o")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.title("MLP Test Accuracy")

plt.tight_layout()
plt.savefig("images/mlp_curve.png", dpi=150)
print("saved: images/mlp_curve.png")
