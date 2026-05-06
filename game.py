"""游戏主逻辑"""
import pygame
import config
from physics import PhysicsWorld
from entities import Piece, Striker, create_initial_pieces, create_pockets


class CarromGame:
    """克朗球游戏主类"""
    
    def __init__(self, input_handler=None, renderer=None):
        self.input_handler = input_handler
        self.renderer = renderer  # 用于触发视觉反馈
        self.state = config.STATE_WAITING_FOR_STRIKER
        self.is_black_turn = True  # 黑方先手
        self.game_over = False
        self.winner = None
        
        # 初始化物理世界
        self.physics = PhysicsWorld()
        
        # 创建棋子
        self.pieces = create_initial_pieces()
        for piece in self.pieces:
            self.physics.add_piece(piece)
        
        # 创建口袋（用于渲染）
        self.pockets = create_pockets()
        
        # 创建 striker
        self.striker = Striker()
        self.physics.space.add(self.striker.body, self.striker.shape)
        self._position_striker_on_base_line()
        
        # 瞄准相关
        self.aim_angle = 0
    
    def _position_striker_on_base_line(self):
        """将 striker 放在当前玩家的基准线上"""
        center_x = config.WINDOW_WIDTH // 2
        self.striker.set_position_on_base_line(center_x, self.is_black_turn)
    
    def _on_piece_pocketed(self, piece):
        """棋子入袋回调"""
        if not piece.pocketed:
            # 记录入袋位置用于反馈效果
            pocket_pos = piece.body.position
            piece_type = piece.type
            
            piece.pocketed = True
            # 从物理世界移除
            self.physics.remove_piece(piece)
            # 检查胜利条件
            self._check_win_condition()
            
            # 触发入袋视觉反馈
            if self.renderer:
                self.renderer.add_pocket_feedback(pocket_pos.x, pocket_pos.y, piece_type)
    
    def _on_piece_out_of_bounds(self, piece, pos, speed):
        """棋子高速出界回调"""
        if not piece.pocketed:
            # 记录出界信息
            piece_type = piece.type
            out_x, out_y = pos.x, pos.y
            
            # 标记为已入袋（视为已出局，球数减少）
            piece.pocketed = True
            # 从物理世界移除
            self.physics.remove_piece(piece)
            # 检查胜利条件
            self._check_win_condition()
            
            # 触发聊天消息通知
            if self.renderer:
                self.renderer.add_out_of_bounds_feedback(out_x, out_y, piece_type)
                # 添加系统聊天消息
                speed_int = int(speed)
                self.renderer.add_chat_message(
                    "系统", 
                    f"{'黑' if piece_type == 'black' else '白'}棋以 {speed_int} px/s 出界！", 
                    "text", 
                    False
                )
    
    def _check_win_condition(self):
        """检查是否有人获胜"""
        black_count = sum(1 for p in self.pieces if p.type == Piece.TYPE_BLACK and not p.pocketed)
        white_count = sum(1 for p in self.pieces if p.type == Piece.TYPE_WHITE and not p.pocketed)
        
        if black_count == 0:
            self.game_over = True
            self.winner = "black"
        elif white_count == 0:
            self.game_over = True
            self.winner = "white"
    
    def _get_remaining_counts(self):
        """获取剩余棋子数"""
        black_count = sum(1 for p in self.pieces if p.type == Piece.TYPE_BLACK and not p.pocketed)
        white_count = sum(1 for p in self.pieces if p.type == Piece.TYPE_WHITE and not p.pocketed)
        return black_count, white_count
    
    def update(self, dt, input_result):
        """更新游戏状态"""
        if self.game_over:
            if input_result == "reset":
                self.reset()
            return
        
        # 处理输入
        if input_result:
            self._handle_input(input_result)
        
        # 物理模拟（包含高速出界检测）
        self.physics.step(dt, self.pieces, self._on_piece_out_of_bounds)
        
        # 检测入袋
        self.physics.check_pockets(self.pieces, self._on_piece_pocketed)
        
        # 更新 striker 瞄准角度和位置（根据当前步骤）
        if self.state in [config.STATE_WAITING_FOR_STRIKER, config.STATE_POSITION_CONFIRMED, config.STATE_ANGLE_CONFIRMED]:
            import math
            mouse_pos = pygame.mouse.get_pos()
            
            # 如果还在选位置阶段，让 striker 跟随鼠标在基准线上的投影
            if self.state == config.STATE_WAITING_FOR_STRIKER:
                mouse_x = mouse_pos[0]
                self.striker.set_position_on_base_line(mouse_x, self.is_black_turn)
            
            # 只有位置确认但未确认角度时，才更新瞄准角度（选角度阶段）
            if self.state == config.STATE_POSITION_CONFIRMED:
                striker_pos = self.striker.get_position()
                self.aim_angle = math.atan2(
                    mouse_pos[1] - striker_pos[1],
                    mouse_pos[0] - striker_pos[0]
                )
        
        # 检查是否停止
        if self.state == config.STATE_SHOOTING:
            if self.physics.all_bodies_stopped():
                self.state = config.STATE_RESOLVING
                self._end_turn()
    
    def _handle_input(self, input_result):
        """处理输入事件"""
        if isinstance(input_result, tuple):
            event_type, data = input_result
            
            if event_type == "confirm_position":
                # 第一步：确认位置
                if self.state == config.STATE_WAITING_FOR_STRIKER:
                    x, y = data
                    self.striker.set_position_on_base_line(x, self.is_black_turn)
                    self.state = config.STATE_POSITION_CONFIRMED
            
            elif event_type == "confirm_angle":
                # 第二步：确认角度
                if self.state == config.STATE_POSITION_CONFIRMED:
                    self.state = config.STATE_ANGLE_CONFIRMED
            
            elif event_type == "shoot":
                # 第三步：击球
                power = data
                if self.state == config.STATE_ANGLE_CONFIRMED and power > 0:
                    self.striker.shoot(self.aim_angle, power)
                    self.state = config.STATE_SHOOTING
            
            elif event_type == "back_to_angle":
                # 返回角度选择
                if self.state == config.STATE_ANGLE_CONFIRMED:
                    self.state = config.STATE_POSITION_CONFIRMED
            
            elif event_type == "back_to_position":
                # 返回位置选择
                if self.state == config.STATE_POSITION_CONFIRMED:
                    self.state = config.STATE_WAITING_FOR_STRIKER
                    self._position_striker_on_base_line()
            
            elif event_type == "scroll_chat":
                # 滚动聊天消息
                scroll_amount = data  # 正值向上滚动，负值向下
                if self.renderer:
                    self.renderer.scroll_chat_messages(scroll_amount)
        
        elif input_result == "reset":
            self.reset()
        
        elif input_result == "quit":
            return "quit"
    
    def _end_turn(self):
        """结束当前回合"""
        # 简化的轮流：固定黑白交替
        self.is_black_turn = not self.is_black_turn
        self.state = config.STATE_WAITING_FOR_STRIKER
        self._position_striker_on_base_line()
        # 重置 input_handler 状态
        if self.input_handler:
            self.input_handler.reset_for_new_turn()
    
    def reset(self):
        """重置游戏"""
        # 移除现有棋子
        for piece in self.pieces:
            if not piece.pocketed:
                self.physics.remove_piece(piece)
        
        # 重新创建
        self.pieces = create_initial_pieces()
        for piece in self.pieces:
            self.physics.add_piece(piece)
        
        # 重置状态
        self.state = config.STATE_WAITING_FOR_STRIKER
        self.is_black_turn = True
        self.game_over = False
        self.winner = None
        self._position_striker_on_base_line()
        # 重置 input_handler
        if self.input_handler:
            self.input_handler.reset_for_new_turn()
    
    def get_striker_pos(self):
        """获取 striker 位置"""
        return self.striker.get_position()
    
    def get_aim_angle(self):
        """获取瞄准角度"""
        return self.aim_angle
    
    def get_power_ratio(self):
        """获取蓄力百分比 - 从 input_handler"""
        if self.input_handler:
            return self.input_handler.get_power_ratio()
        return 0
