"""克朗球游戏入口"""
import pygame
import sys
from config import WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, FPS
from game import CarromGame
from renderer import Renderer
from input_handler import InputHandler


def main():
    """主函数"""
    # 初始化 Pygame
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()
    
    # 创建游戏对象（先创建 renderer，再创建 input_handler 以便传递 renderer，最后创建 game）
    renderer = Renderer(screen)
    input_handler = InputHandler(renderer)
    game = CarromGame(input_handler, renderer)
    
    # 添加测试聊天消息（演示用）
    renderer.add_chat_message("系统", "欢迎来到 Carrom！", "text", False)
    renderer.add_chat_message("玩家1", "准备开始游戏", "text", False)
    renderer.add_chat_message("我", "好的，开始吧！", "text", True)
    
    running = True
    
    while running:
        # 计算 delta time
        dt = clock.tick(FPS) / 1000.0
        
        # 处理输入
        input_result = input_handler.update()
        
        if input_result == "quit":
            running = False
            continue
        
        # 更新游戏逻辑
        result = game.update(dt, input_result)
        if result == "quit":
            running = False
            continue
        
        # 不再需要在主循环更新蓄力（改为滚轮控制）
        
        # 渲染
        renderer.clear()
        renderer.draw_board()
        renderer.draw_pockets(game.pockets)
        
        # 绘制棋子
        for piece in game.pieces:
            renderer.draw_piece(piece)
        
        # 绘制 striker
        renderer.draw_striker(game.striker)
        
        # 绘制入袋反馈效果
        renderer.update_and_draw_pocket_feedbacks()
        
        # 绘制出界反馈效果
        renderer.update_and_draw_out_of_bounds_feedbacks()
        
        # 绘制瞄准线（位置确认后显示）
        if game.state in ["position_confirmed", "angle_confirmed"]:
            striker_pos = game.get_striker_pos()
            aim_angle = game.get_aim_angle()
            power_ratio = game.get_power_ratio()
            renderer.draw_aim_line(striker_pos, aim_angle, power_ratio)
        
        # 绘制UI
        black_remaining, white_remaining = game._get_remaining_counts()
        renderer.draw_ui(
            game.is_black_turn, black_remaining, white_remaining,
            game.game_over, game.winner, game.state, game.get_power_ratio(),
            game  # 传入 game 对象以便访问预设
        )
        
        renderer.flip()
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
