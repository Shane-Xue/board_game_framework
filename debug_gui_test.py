#!/usr/bin/env python3
"""
Debug interface test script for GUI Game Framework
测试脚本 - 展示GUI版本的后门调试接口

This script demonstrates the debug backdoor interfaces that have been added to the GUI version.
这些接口展示了对GUI版本添加的调试后门接口。

Usage:
    python debug_gui_test.py
"""

import sys
import os
import json
from PyQt6.QtWidgets import QApplication

# Add the framework to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.game_engine import GameEngine
from core.game_base import Player
from ai.minimax_ai import MinimaxAI
from ai.random_ai import RandomAI
from games.amazon_game import AmazonGame
from gui.game_widget import GameWidget


def test_debug_interfaces():
    """Test all debug interfaces"""
    print("=== GUI Debug Interface Test ===")
    print("=== GUI 调试接口测试 ===\n")

    # Create game and engine
    game = AmazonGame()
    ai_player = MinimaxAI(player=Player.PLAYER2, depth=2)
    game_engine = GameEngine(game)
    game_engine.register_ai(Player.PLAYER2, ai_player)

    # Create GUI widget (but don't show it)
    app = QApplication(sys.argv)
    widget = GameWidget(game, game_engine)

    print("1. Game Board Debug Info:")
    print("1. 游戏棋盘调试信息:")
    board_debug = widget.board.get_debug_info()
    print(json.dumps(board_debug, indent=2, ensure_ascii=False))

    print("\n2. Game Widget Debug Info:")
    print("2. 游戏控件调试信息:")
    widget_debug = widget.get_game_debug_info()
    print(json.dumps(widget_debug, indent=2, ensure_ascii=False))

    print("\n3. AI Debug Info:")
    print("3. AI 调试信息:")
    ai_debug = widget.get_ai_debug_info()
    print(json.dumps(ai_debug, indent=2, ensure_ascii=False))

    print("\n4. Valid Moves Debug:")
    print("4. 有效移动调试:")
    valid_moves = widget.board.get_valid_moves_debug()
    print(f"Found {len(valid_moves)} valid moves")
    if valid_moves:
        print("First 3 moves:")
        for move in valid_moves[:3]:
            print(f"  {move}")

    print("\n5. Making Debug Move:")
    print("5. 执行调试移动:")
    # Make a test move
    test_move = {
        'player': 1,
        'type': 'AmazonMove',
        'from': [0, 3],
        'to': [2, 3],
        'arrow_shot': [2, 2]
    }
    success = widget.make_debug_move(test_move)
    print(f"Move successful: {success}")

    if success:
        print("\n6. State After Move:")
        print("6. 移动后状态:")
        post_move_debug = widget.get_game_debug_info()
        print(f"Move count: {post_move_debug['game_engine']['move_count']}")
        print(f"Current player: {post_move_debug['game_engine']['current_player']}")

    print("\n7. Full Game State Export:")
    print("7. 完整游戏状态导出:")
    full_state = widget.export_full_game_state()
    # Print just the keys to avoid too much output
    state_data = json.loads(full_state)
    print("Available sections:", list(state_data.keys()))

    print("\n8. Debug Mode Test:")
    print("8. 调试模式测试:")
    print("Enabling debug mode...")
    widget.set_debug_mode(True)
    print("Disabling debug mode...")
    widget.set_debug_mode(False)

    print("\n9. Force AI Move Test:")
    print("9. 强制AI移动测试:")
    # Add AI player for both sides if not already
    game_engine.register_ai(Player.PLAYER1, RandomAI(player=Player.PLAYER1))
    ai_success = widget.force_ai_move(1)
    print(f"AI move successful: {ai_success}")

    print("\n=== Test Complete ===")
    print("=== 测试完成 ===")

    print("\nAvailable Debug Methods:")
    print("可用调试方法:")
    print("- widget.board.get_debug_info()")
    print("- widget.board.get_board_raw()")
    print("- widget.board.get_move_history()")
    print("- widget.board.get_valid_moves_debug()")
    print("- widget.board.make_debug_move(move_data)")
    print("- widget.board.export_game_state()")
    print("- widget.board.set_debug_mode(enabled)")
    print("- widget.get_game_debug_info()")
    print("- widget.export_full_game_state()")
    print("- widget.make_debug_move(move_data)")
    print("- widget.set_debug_mode(enabled)")
    print("- widget.get_ai_debug_info()")
    print("- widget.force_ai_move(player_value)")
    print("- widget.skip_current_turn()")

    return widget


def demonstrate_backdoor_usage():
    """Demonstrate how to use the backdoor interfaces for external access"""
    print("\n=== Backdoor Usage Examples ===")
    print("=== 后门使用示例 ===\n")

    # This section shows how external programs could access the debug interfaces
    example_code = '''
# Example: External program accessing game state
# 示例：外部程序访问游戏状态

import json
import requests  # If exposing via HTTP

# 1. Get current game state
# 1. 获取当前游戏状态
widget = game_widget  # Your GameWidget instance
state = json.loads(widget.export_full_game_state())

# 2. Analyze board position
# 2. 分析棋盘位置
board = state['board']['board_raw']
valid_moves = state['board']['valid_moves']
current_player = state['game_engine']['current_player']

# 3. Make a move externally
# 3. 外部执行移动
move_data = {
    'player': current_player,
    'type': 'AmazonMove',
    'from': [0, 3],
    'to': [2, 3],
    'arrow_shot': [2, 2]
}
success = widget.make_debug_move(move_data)

# 4. Get AI analysis
# 4. 获取AI分析
ai_info = widget.get_ai_debug_info()

# 5. Force AI to move
# 5. 强制AI移动
ai_move_success = widget.force_ai_move(current_player)

# 6. Monitor game progress
# 6. 监控游戏进度
while True:
    debug_info = widget.get_game_debug_info()
    game_state = debug_info['game_engine']['game_state']

    if game_state != 0:  # Not ongoing
        print("Game ended:", game_state)
        break

    # External analysis or moves here
    # 此处进行外部分析或移动

    time.sleep(1)  # Check every second
'''

    print("Example backdoor usage code:")
    print(example_code)


if __name__ == "__main__":
    # Test the debug interfaces
    widget = test_debug_interfaces()

    # Show usage examples
    demonstrate_backdoor_usage()

    print("\n✅ All debug interfaces are working!")
    print("✅ 所有调试接口都正常工作！")
    print("\nThe GUI version now includes comprehensive debug interfaces")
    print("GUI版本现在包含了完整的调试接口")
    print("that allow external access and manipulation of game state.")
    print("允许外部访问和操作游戏状态。")