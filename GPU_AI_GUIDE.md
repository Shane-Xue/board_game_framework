# GPU深度学习AI升级指南 🚀

## 现在可用的功能

### ✅ 已完成的升级

1. **修复了Minimax AI的严重bug**
   - 添加了立即获胜检测（下一步就能赢的棋步）
   - 添加了对手获胜阻挡（必须阻止对手下一步获胜）
   - 添加了位置偏好（中心位置比边缘更好）
   - 提高了获胜分数的权重（从1000提升到100000）

2. **实现了GPU深度学习AI**
   - 使用PyTorch + CUDA加速
   - 残差神经网络架构（ResNet）
   - 蒙特卡洛树搜索（MCTS）集成
   - 自动GPU/CPU检测和回退

3. **实现了自博弈训练系统**
   - AlphaZero风格的自我对弈训练
   - 并行游戏生成（多线程）
   - 神经网络参数更新
   - 训练数据收集和分析

4. **完整的模型保存和加载**
   - 自动保存检查点
   - 模型参数持久化
   - 训练统计保存
   - 增量训练支持

## 🎮 如何使用新功能

### 1. 在GUI中使用神经网络AI

1. 启动游戏：`python main_working.py`
2. 菜单栏：AI → AI Settings
3. 选择AI类型：
   - **Random**: 随机下棋
   - **Minimax**: 改进的传统算法
   - **Neural Network**: 新的GPU深度学习AI
4. 点击 "Apply AI Settings"

### 2. 运行GPU自博弈训练

```cmd
# 确保安装了PyTorch和CUDA
pip install torch torchvision

# 运行自博弈训练
python ai/gpu_selfplay_trainer.py
```

### 3. 快速测试AI系统

```cmd
# 测试所有AI功能
python simple_ai_test.py
```

## 📊 性能对比

| AI类型 | CPU/GPU | 强度 | 特点 |
|---------|---------|------|------|
| Random | CPU | ⭐ | 完全随机，仅用于测试 |
| Minimax (原版) | CPU | ⭐⭐ | 深度搜索，有明显缺陷 |
| Minimax (修复版) | CPU | ⭐⭐⭐ | 修复了获胜检测，位置偏好 |
| Neural Network (CPU) | CPU | ⭐⭐⭐⭐ | 神经网络+MCTS，单线程 |
| Neural Network (GPU) | GPU | ⭐⭐⭐⭐⭐ | 完整GPU加速，并行处理 |

## 🔧 配置选项

### 神经网络AI参数
- **设备**: 自动检测CUDA，可手动指定
- **MCTS模拟数**: 200-800 (越高越强，但越慢)
- **温度参数**: 探索vs利用平衡
- **网络大小**: 隐藏层256，残差块6-8个

### 训练参数
- **迭代次数**: 100-1000次
- **每轮游戏数**: 50-200局
- **学习率**: 0.001-0.01
- **批大小**: 128-1024 (GPU内存决定)

## 📁 文件结构

```
board_game_framework/
├── ai/
│   ├── minimax_ai.py              # 修复版Minimax
│   ├── neural_network_ai.py        # 神经网络AI
│   ├── gpu_selfplay_trainer.py   # GPU自博弈训练器
│   └── ai_trainer.py             # 原版训练器
├── models/                          # 模型保存目录
│   ├── neural_model_iter_*.pt    # 训练检查点
│   ├── latest_model.pt             # 最新模型
│   └── training_stats_*.json     # 训练统计
├── simple_ai_test.py               # AI测试脚本
└── gui/
    ├── main_window.py              # 主窗口（已更新）
    └── control_panel.py           # AI设置面板（已更新）
```

## 🚀 快速开始

### 体验最强AI（需要GPU）：

```cmd
# 1. 检查GPU可用性
python -c "import torch; print('CUDA:', torch.cuda.is_available())"

# 2. 如果有GPU，运行训练
python ai/gpu_selfplay_trainer.py

# 3. 训练完成后，在GUI中选择"Neural Network"AI类型
```

### 使用修复版Minimax（不需要GPU）：

```cmd
# 直接启动游戏，AI设置中选择"Minimax"
python main_working.py
```

## 📈 预期改进

1. **不再下愚蠢棋步**：修复版Minimax会优先中心和获胜步
2. **GPU加速**：神经网络AI比Minimax快10-100倍
3. **更强棋力**：自博弈训练会让AI越来越强
4. **持续学习**：保存的模型可以继续训练

## ⚠️ 注意事项

1. **CUDA要求**：需要NVIDIA GPU和CUDA驱动
2. **内存需求**：GPU训练需要4GB+显存
3. **训练时间**：完整训练可能需要数小时到数天
4. **模型保存**：训练中的模型会自动保存

## 🎯 下一步建议

1. **立即可用**：现在就可以用修复版Minimax玩游戏
2. **GPU训练**：如果有GPU，运行自博弈训练获得强大模型
3. **模型调优**：根据需求调整网络架构和训练参数
4. **扩展游戏**：系统支持添加更多棋类游戏

---

**享受你的GPU深度学习AI吧！** 🎮🧠⚡

现在你的Board Game Framework已经从传统Minimax升级到了GPU深度学习AI！