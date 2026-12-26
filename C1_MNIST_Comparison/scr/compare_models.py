import csv

import matplotlib.pyplot as plt


def load_metrics(path):
    loss_list = []
    acc_list = []

    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            loss_list.append(float(row["train_loss"]))
            acc_list.append(float(row["test_accuracy"]))

    return loss_list, acc_list


mlp_loss, mlp_acc = load_metrics("results/mlp_metrics.csv")
cnn_loss, cnn_acc = load_metrics("results/cnn_metrics.csv")

epochs = range(1, len(mlp_loss) + 1)

plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.plot(epochs, mlp_loss, marker="o", label="MLP")
plt.plot(epochs, cnn_loss, marker="s", label="CNN")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.title("Training Loss Comparison")
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(epochs, mlp_acc, marker="o", label="MLP")
plt.plot(epochs, cnn_acc, marker="s", label="CNN")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.title("Test Accuracy Comparison")
plt.legend()

plt.tight_layout()
plt.savefig("images/model_comparison.png", dpi=150)

print(f"MLP final accuracy: {mlp_acc[-1]:.4f}")
print(f"CNN final accuracy: {cnn_acc[-1]:.4f}")
print("saved: images/model_comparison.png")
