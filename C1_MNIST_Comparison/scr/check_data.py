from torch.utils.data import DataLoader
from torchvision import datasets, transforms

# 把图片转成形状为 1×28×28、数值在 0~1 的张量
transform = transforms.ToTensor()

# 加载训练集和测试集；首次运行会自动下载 MNIST
train_set = datasets.MNIST(root="data", train=True, download=True, transform=transform)
test_set = datasets.MNIST(root="data", train=False, download=True, transform=transform)

train_loader = DataLoader(train_set, batch_size=64, shuffle=True)

images, labels = next(iter(train_loader))

print("images shape:", images.shape)  # 应为 64×1×28×28
print("labels shape:", labels.shape)  # 应为 64
print("first 5 labels:", labels[:5])