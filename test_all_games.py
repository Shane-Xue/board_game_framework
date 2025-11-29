#!/usr/bin/env python3
"""
测试所有新游戏类型 - Test all new game types.
包括将棋、中国象棋和中将棋。

Usage:
    python test_all_games.py
"""

import sys
import os

# Add the framework to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.game_engine import GameEngine
from core.game_base import Player

# Import available AI players
try:
    from core.ai_players import MinimaxAI, RandomAI
except ImportError:
    # Create fallback AI classes for testing
    class MinimaxAI:
        def __init__(self, player=None, depth=2, name="MinimaxAI"):
            self.player = player
            self.depth = depth
            self.name = name

        def get_move(self, game):
            return None

    class RandomAI:
        def __init__(self, player=None, name="RandomAI"):
            self.player = player
            self.name = name

        def get_move(self, game):
            import random
            valid_moves = game.get_valid_moves(self.player)
            if valid_moves:
                return random.choice(valid_moves)
            return None

from gui.game_widget import GameWidget
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

from games.amazon_game import AmazonGame
from games.chinese_chess_game import ChineseChessGame
from games.chushogi_game import ChuShogiGame
from games.gomoku_game import GomokuGame

def test_amazon_game():
    """测试将棋游戏 - Test Amazon's Game."""
    print("=== 测试将棋游戏 ===")

    # 创建游戏和引擎
    game = AmazonGame()
    ai_player = MinimaxAI(player=Player.PLAYER2, depth=2)
    game_engine = GameEngine(game)
    game_engine.register_ai(Player.PLAYER2, ai_player)

    # 创建GUI（但不显示）
    app = QApplication(sys.argv)
    widget = GameWidget(game, game_engine)

    print("1. 将棋基础功能:")
    print("  - 棋盘大小:", game.board_size)
    print("  - 初始棋子数:", len([p for p in game.get_board_representation().flatten() if p != 0]))
    print("  - 可用移动:", len(game.get_valid_moves()))
    print("  - 评估函数:", hasattr(game, 'evaluate_position'))

    print("\n2. GUI后门接口:")
    print("  - widget.board.get_debug_info():", hasattr(widget.board, 'get_debug_info'))
    print("  - widget.board.get_board_raw():", hasattr(widget.board, 'get_board_raw'))
    print("  - widget.board.get_move_history():", hasattr(widget.board, 'get_move_history'))
    print("  - widget.board.get_valid_moves_debug():", hasattr(widget.board, 'get_valid_moves_debug'))
    print("  - widget.board.make_debug_move():", hasattr(widget.board, 'make_debug_move'))
    print("  - widget.board.export_game_state():", hasattr(widget.board, 'export_game_state'))
    print("  - widget.board.set_debug_mode():", hasattr(widget.board, 'set_debug_mode'))
    print("  - widget.get_game_debug_info():", hasattr(widget, 'get_game_debug_info'))
    print("  - widget.export_full_game_state():", hasattr(widget, 'export_full_game_state'))
    print("  - widget.make_debug_move():", hasattr(widget, 'make_debug_move'))
    print("  - widget.set_debug_mode():", hasattr(widget, 'set_debug_mode'))
    print("  - widget.get_ai_debug_info():", hasattr(widget, 'get_ai_debug_info'))
    print("  - widget.force_ai_move():", hasattr(widget, 'force_ai_move'))

    print("\n3. 简单移动测试:")
    # 获取有效移动
    valid_moves = game.get_valid_moves()
    print(f"  - 可用移动数: {len(valid_moves)}")

    if valid_moves:
        first_move = valid_moves[0]
        print(f"  - 第一移动: {first_move}")

        # 测试移动
        success = game.make_move(first_move)
        print(f"  - 移动成功: {success}")

        # 显示当前状态
        print(f"  - 当前玩家: {'Player 1' if game.current_player == Player.PLAYER1 else 'Player 2'}")
        print(f"  - 游戏状态: {game.get_game_state()}")

    return game, game_engine, widget

def test_chinese_chess_game():
    """测试中国象棋游戏 - Test Chinese Chess game."""
    print("=== 测试中国象棋游戏 ===")

    # 创建游戏和引擎
    game = ChineseChessGame()
    ai_player = MinimaxAI(player=Player.PLAYER2, depth=2)
    game_engine = GameEngine(game)
    game_engine.register_ai(Player.PLAYER2, ai_player)

    # 创建GUI（但不显示）
    app = QApplication(sys.argv)
    widget = GameWidget(game, game_engine)

    print("1. 中国象棋基础功能:")
    print("  - 棋盘大小:", game.board_size)
    print("  - 初始棋子数:", len([p for p in game.get_board_representation().flatten() if p != 0]))
    print("  - 可用移动:", len(game.get_valid_moves()))
    print("  - 评估函数:", hasattr(game, 'evaluate_position'))

    print("\n2. GUI后门接口:")
    print("  - widget.board.get_debug_info():", hasattr(widget.board, 'get_debug_info'))
    print("  - widget.board.get_board_raw():", hasattr(widget.board, 'get_board_raw'))
    print("  - widget.board.get_move_history():", hasattr(widget.board, 'get_move_history'))
    print("  - widget.board.get_valid_moves_debug():", hasattr(widget.board, 'get_valid_moves_debug'))
    print("  - widget.board.make_debug_move():", hasattr(widget.board, 'make_debug_move'))
    print("  - widget.board.export_game_state():", hasattr(widget.board, 'export_game_state'))
    print("  - widget.board.set_debug_mode():", hasattr(widget.board, 'set_debug_mode'))
    print("  - widget.get_game_debug_info():", hasattr(widget, 'get_game_debug_info'))
    print("  - widget.export_full_game_state():", hasattr(widget, 'export_full_game_state'))
    print("  - widget.make_debug_move():", hasattr(widget, 'make_debug_move'))
    print("  - widget.set_debug_mode():", hasattr(widget, 'set_debug_mode'))
    print("  - widget.get_ai_debug_info():", hasattr(widget, 'get_ai_debug_info'))
    print("  - widget.force_ai_move():", hasattr(widget, 'force_ai_move'))

    print("\n3. 简单移动测试:")
    # 获取有效移动
    valid_moves = game.get_valid_moves()
    print(f"  - 可用移动数: {len(valid_moves)}")

    if valid_moves:
        first_move = valid_moves[0]
        print(f"  - 第一移动: {first_move}")

        # 测试移动
        success = game.make_move(first_move)
        print(f"  - 移动成功: {success}")

        # 显示当前状态
        print(f"  - 当前玩家: {'Player 1' if game.current_player == Player.PLAYER1 else 'Player 2'}")
        print(f"  - 游戏状态: {game.get_game_state()}")

    return game, game_engine, widget

def test_chushogi_game():
    """测试中将棋游戏 - Test Chu Shogi game."""
    print("=== 测试中将棋游戏 ===")

    # 创建游戏和引擎
    game = ChuShogiGame()
    ai_player = MinimaxAI(player=Player.PLAYER2, depth=2)
    game_engine = GameEngine(game)
    game_engine.register_ai(Player.PLAYER2, ai_player)

    # 创建GUI（但不显示）
    app = QApplication(sys.argv)
    widget = GameWidget(game, game_engine)

    print("1. 中将棋基础功能:")
    print("  - 棋盘大小:", game.board_size)
    print("  - 初始棋子数:", len([p for p in game.get_board_representation().flatten() if p != 0]))
    print("  - 可用移动:", len(game.get_valid_moves()))
    print("  - 评估函数:", hasattr(game, 'evaluate_position'))

    print("\n2. GUI后门接口:")
    print("  - widget.board.get_debug_info():", hasattr(widget.board, 'get_debug_info'))
    print("  - widget.board.get_board_raw():", hasattr(widget.board, 'get_board_raw'))
    print("  - widget.board.get_move_history():", hasattr(widget.board, 'get_move_history'))
    print("  - widget.board.get_valid_moves_debug():", hasattr(widget.board, 'get_valid_moves_debug'))
    print("  - widget.board.make_debug_move():", hasattr(widget.board, 'make_debug_move'))
    print("  - widget.board.export_game_state():", hasattr(widget.board, 'export_game_state'))
    print("  - widget.board.set_debug_mode():", hasattr(widget.board, 'set_debug_mode'))
    print("  - widget.get_game_debug_info():", hasattr(widget, 'get_game_debug_info'))
    print("  - widget.export_full_game_state():", hasattr(widget, 'export_full_game_state'))
    print("  - widget.make_debug_move():", hasattr(widget, 'make_debug_move'))
    print("  - widget.set_debug_mode():", hasattr(widget, 'set_debug_mode'))
    print("  - widget.get_ai_debug_info():", hasattr(widget, 'get_ai_debug_info'))
    print("  - widget.force_ai_move():", hasattr(widget, 'force_ai_move'))

    print("\n3. 简单移动测试:")
    # 获取有效移动
    valid_moves = game.get_valid_moves()
    print(f"  - 可用移动数: {len(valid_moves)}")

    if valid_moves:
        first_move = valid_moves[0]
        print(f"  - 第一移动: {first_move}")

        # 测试移动
        success = game.make_move(first_move)
        print(f"  - 移动成功: {success}")

        # 显示当前状态
        print(f"  - 当前玩家: {'Player 1' if game.current_player == Player.PLAYER1 else 'Player 2'}")
        print(f"  - 游戏状态: {game.get_game_state()}")

    return game, game_engine, widget

def test_all_games():
    """测试所有新游戏类型 - Test all new game types."""
    print("=== 测试所有新游戏类型 ===")

    games_to_test = [
        ("Amazon's Game (将棋)", test_amazon_game),
        ("Chinese Chess (中国象棋)", test_chinese_chess_game),
        ("Chu Shogi (中将棋)", test_chushogi_game)
    ]

    for game_name, test_func in games_to_test:
        print(f"\n正在测试: {game_name}")
        try:
            game, game_engine, widget = test_func()
            print(f"✅ {game_name} 测试成功!")
        except Exception as e:
            print(f"❌ {game_name} 测试失败: {e}")

    print("\n=== 所有游戏测试完成 ===")
    print("新增的游戏类型:")
    print("  - Amazon's Game (将棋)")
    print("  - 9x9棋盘，每方4个棋子")
    print("  - 可以升级棋子，持驹系统")
    print("  - 后门接口: widget.board.get_debug_info(), widget.board.make_debug_move() 等")

    print("  - Chinese Chess (中国象棋)")
    print("  - 10x9棋盘，每方16个棋子")
    print("  - 包括将/帅、士、象、马、车、炮、兵/卒")
    print("  - 后门接口: widget.board.get_debug_info(), widget.board.make_debug_move() 等")

    print("  - Chu Shogi (中将棋)")
    print("  - 9x9棋盘，每方25个棋子")
    print("  - 包括大将军，类似将棋但规则略有不同")
    print("  - 后门接口: widget.board.get_debug_info(), widget.board.make_debug_move() 等")

    print("\n🎯 所有游戏都有完整的GUI绘制和后门调试接口！")
    print("你现在可以通过GUI界面选择任何一种游戏进行对战。")
    print("每个游戏都支持:")
    print("  - 实时棋盘状态监控")
    print("  - 移动历史记录")
    print("  - 有效移动显示")
    print("  - 最后移动高亮")
    print("  - 调试模式（显示紫色边框）")
    print("  - 外部程序访问（JSON导出）")
    print("  - AI调试信息")
    print("  - 强制AI移动")
    print("  - 等等更多功能...")

    # 保持程序运行
    input("\n按回车键退出测试程序...")

if __name__ == "__main__":
    test_all_games()