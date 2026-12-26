import torch.nn as nn


class CNN(nn.Module):
    def __init__(self):
        super().__init__()

        self.net = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),  # 64×1×28×28 -> 64×16×28×28
            nn.ReLU(),
            nn.MaxPool2d(2),                             # 64×16×28×28 -> 64×16×14×14
            nn.Conv2d(16, 32, kernel_size=3, padding=1), # 64×16×14×14 -> 64×32×14×14
            nn.ReLU(),
            nn.MaxPool2d(2),                             # 64×32×14×14 -> 64×32×7×7
            nn.Flatten(),                                # 64×32×7×7 -> 64×1568
            nn.Linear(32 * 7 * 7, 128),
            nn.ReLU(),
            nn.Linear(128, 10),
        )

    def forward(self, x):
        return self.net(x)
