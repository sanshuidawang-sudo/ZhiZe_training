import torch.nn as nn


class MLP(nn.Module):
    def __init__(self):
        super().__init__()

        self.net = nn.Sequential(
            nn.Flatten(),          # 64×1×28×28 -> 64×784
            nn.Linear(784, 256),
            nn.ReLU(),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Linear(128, 10),    # 输出 0~9 共 10 个类别的分数
        )

    def forward(self, x):
        return self.net(x)
