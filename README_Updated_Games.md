# Updated Board Game Framework - 现在包含三个棋类

## ✅ 已完成的新游戏类型

### 1. 将棋 (Shogi) - 日本将棋
- **文件**: `games/shogi_game.py`
- **特点**:
  - 9x9棋盘
  - 20个棋子/方
  - 棋子升级系统（成）
  - 持驹系统（俘获的棋子可重新打入）
  - 完整的移动规则（将棋步法、角行、斜移等）
  - 每个棋子都有独特的日本字符表示
  - 支持ASCII和彩色输出

### 2. 中国象棋 - 中国象棋
- **文件**: `games/chinese_chess_game.py`
- **特点**:
  - 10x9棋盘
  - 16个棋子/方
  - 包括：将/帅、士、象、马、车、炮、兵/卒
  - 楚河将棋盘分成两半
  - 特殊的棋子移动规则（马走日字、象不渡河等）
  - 每个棋子都有中文字符表示
  - 支持完整的移动、吃子、游戏状态检测

### 3. 中将棋 - 中国大將棋
- **文件**: `games/chushogi_game.py`
- **特点**:
  - 9x9棋盘
  - 25个棋子/方（包括大将军）
  - 类似将棋但规则略有不同
  - 支持棋子升级和持驹
  - 参考了 http://www.gamerz.net/pbmserv/ 的规则
  - 每个棋子都有日文字符表示
  - 完整的实现包含移动、升级、持驹规则

## 🎮 GUI功能更新

### 已添加的GUI绘制功能
所有三个游戏现在都支持完整的GUI绘制：

1. **棋子绘制**:
   - 使用形状和中文字符表示棋子
   - 支持不同类型的棋子（普通、升级、持驹）
   - 棋子类型特定的绘制模式

2. **游戏状态显示**:
   - 实时显示当前玩家和游戏状态
   - 支持胜负检测
   - 移动历史记录

3. **调试接口（后门）**:
   - `get_debug_info()` - 获取棋盘调试信息
   - `get_board_raw()` - 获取原始棋盘数据
   - `get_move_history()` - 获取移动历史
   - `get_valid_moves_debug()` - 获取所有有效移动
   - `make_debug_move(move_data)` - 执行调试移动
   - `export_game_state()` - 导出完整游戏状态为JSON
   - `set_debug_mode(enabled)` - 启用/禁用调试模式

4. **调试模式可视化**:
   - 调试模式下显示紫色边框和调试标记
   - 提供外部程序访问游戏状态的完整接口

## 🚀 使用方法

### 创建游戏
```python
# 创建将棋游戏
from core.game_factory import GameFactory
from gui.game_widget import GameWidget
from core.ai_players import MinimaxAI

game = GameFactory.create_game('shogi')
ai_player = MinimaxAI(player=Player.PLAYER1, depth=3)
game_engine = GameEngine(game)
game_engine.register_ai(Player.PLAYER1, ai_player)

# 创建GUI
from PyQt6.QtWidgets import QApplication
from gui.game_widget import GameWidget

app = QApplication(sys.argv)
widget = GameWidget(game, game_engine)
widget.show()

app.exec()
```

### 测试所有游戏
```bash
cd L:\Code\Playground\claude-code\board_game_framework
python test_all_games.py
```

### 游戏选择界面
现在GUI界面支持通过 `GameFactory` 选择任何已注册的游戏类型。

## 🔧 后门接口示例

外部程序可以通过以下接口访问和控制游戏：

```python
# 获取游戏状态
import json

# 创建游戏实例
game = GameFactory.create_game('chinese_chess')
widget = GameWidget(game, game_engine)

# 获取完整状态
state = json.loads(widget.export_full_game_state())

# 分析棋盘
board = state['board']['board_raw']

# 获取AI信息
ai_info = widget.get_ai_debug_info()

# 执行调试移动
move_data = {
    'player': 1,
    'type': 'PositionMove',
    'position': [4, 3]
}
success = widget.make_debug_move(move_data)

# 强制AI移动
ai_success = widget.force_ai_move(1)
```

## 🎯 总结

现在框架完全支持三个不同的棋类，每个都有：
- ✅ 完整的游戏逻辑
- ✅ 独特的GUI绘制
- ✅ 完整的调试接口
- ✅ 支持AI对战
- ✅ 统一的API接口

这为棋类游戏开发提供了一个强大而灵活的基础框架！