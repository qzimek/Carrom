"""游戏主逻辑"""
import pygame
import math
import config
from physics import PhysicsWorld
from entities import Piece, Striker, create_initial_pieces, create_pockets
from dataclasses import dataclass
from typing import List


@dataclass
class ShotPreset:
    """击球预设数据结构"""
    name: str
    x: float
    angle: float
    power: float
    for_black: bool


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
        
        # 击球预设列表
        self.shot_presets: List[ShotPreset] = []
        
        # 当前回合的临时预设（准备阶段创建，保存后清空，回合结束未保存则丢弃）
        self.current_temp_preset: Optional[ShotPreset] = None
        
        # 最后一次击球的参数（用于在击球后保存预设）
        self.last_shot_params = None  # (x, angle, power)
        
        # 击球后保存状态跟踪
        self.has_saved_this_shot = False  # 击球后是否已保存
        
        # 本回合是否打入红球（Queen）——打入则获得额外回合
        self.queen_pocketed_this_turn = False
    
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
            
            # 检查是否打入红球（获得额外回合）
            if piece_type == 'queen':
                self.queen_pocketed_this_turn = True
                # 右侧聊天提示
                if self.renderer:
                    self.renderer.add_chat_message(
                        "系统",
                        "红球入袋！获得额外回合！",
                        "text",
                        False
                    )
            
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
                    # 创建临时预设（保存当前准备状态）
                    striker_x = self.striker.body.position.x
                    power_ratio = self.get_power_ratio()
                    self.current_temp_preset = ShotPreset(
                        name="temp",  # 临时名称，保存时会重新生成
                        x=striker_x,
                        angle=self.aim_angle,
                        power=power_ratio,
                        for_black=self.is_black_turn
                    )
            
            elif event_type == "shoot":
                # 第三步：击球
                power = data
                if self.state == config.STATE_ANGLE_CONFIRMED and power > 0:
                    # 保存击球前的参数，用于后续保存预设
                    striker_x = self.striker.body.position.x
                    self.last_shot_params = (striker_x, self.aim_angle, power / config.MAX_POWER)
                    self.striker.shoot(self.aim_angle, power)
                    self.state = config.STATE_SHOOTING
            
            elif event_type == "back_to_angle":
                # 返回角度选择
                if self.state == config.STATE_ANGLE_CONFIRMED:
                    self.state = config.STATE_POSITION_CONFIRMED
                    # 清除临时预设（放弃这次准备）
                    self.current_temp_preset = None
            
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
            
            elif event_type == "save_preset":
                # 保存当前击球预设
                preset_name = data
                self.save_shot_preset(preset_name)
            
            elif event_type == "load_preset":
                # 加载击球预设
                preset_idx = data
                self.load_shot_preset(preset_idx)
            
            elif event_type == "delete_preset":
                # 删除击球预设
                preset_idx = data
                self.delete_shot_preset(preset_idx)
        
        elif input_result == "reset":
            self.reset()
        
        elif input_result == "quit":
            return "quit"
    
    def _end_turn(self):
        """结束当前回合"""
        # 判断是否切换回合：打入红球则继续由当前方击球
        if self.queen_pocketed_this_turn:
            # 获得额外回合，不切换玩家
            pass
        else:
            # 正常轮流
            self.is_black_turn = not self.is_black_turn
        
        self.state = config.STATE_WAITING_FOR_STRIKER
        self._position_striker_on_base_line()
        # 重置 input_handler 状态
        if self.input_handler:
            self.input_handler.reset_for_new_turn()
        # 丢弃未保存的临时预设，重置击球后保存标记
        self.current_temp_preset = None
        self.has_saved_this_shot = False
        self.last_shot_params = None
        # 重置红球标记
        self.queen_pocketed_this_turn = False
    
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
        # 重置保存相关状态
        self.current_temp_preset = None
        self.has_saved_this_shot = False
        self.last_shot_params = None
        self.queen_pocketed_this_turn = False
    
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
    
    def save_shot_preset(self, preset_name=None):
        """保存当前击球状态为预设
        
        支持两种保存时机：
        1. 准备阶段(STATE_ANGLE_CONFIRMED)：保存临时预设，只能保存一次
        2. 击球后(SHOOTING/RESOLVING)：保存这次击球的设定，只能保存一次
        """
        # 检查状态
        if self.state == config.STATE_ANGLE_CONFIRMED:
            if self.current_temp_preset is None:
                return False  # 没有临时预设可保存
            # 使用临时预设的数据
            striker_x = self.current_temp_preset.x
            aim_angle = self.current_temp_preset.angle
            power_ratio = self.current_temp_preset.power
            # 保存后清空临时预设（已保存到列表）
            self.current_temp_preset = None
        elif self.state in [config.STATE_SHOOTING, config.STATE_RESOLVING]:
            if self.has_saved_this_shot:
                return False  # 击球后已保存过
            if self.last_shot_params is None:
                return False
            striker_x, aim_angle, power_ratio = self.last_shot_params
            self.has_saved_this_shot = True  # 标记已保存
        else:
            return False
        
        # 检查是否已达到最大预设数量
        if len(self.shot_presets) >= config.SHOT_PRESETS_MAX:
            return False
        
        # 自动生成名称
        if preset_name is None:
            preset_count = sum(1 for p in self.shot_presets if p.for_black == self.is_black_turn)
            preset_name = f"Preset-{preset_count + 1}"
        
        # 创建预设
        preset = ShotPreset(
            name=preset_name,
            x=striker_x,
            angle=aim_angle,
            power=power_ratio,
            for_black=self.is_black_turn
        )
        
        self.shot_presets.append(preset)
        
        # 添加系统消息
        if self.renderer:
            self.renderer.add_chat_message(
                "系统",
                f"{'黑方' if self.is_black_turn else '白方'}保存了预设: {preset_name}",
                "text",
                False
            )
        
        return True
    
    def load_shot_preset(self, preset_idx):
        """加载击球预设
        
        Args:
            preset_idx: 在完整预设列表中的索引
        """
        if preset_idx < 0 or preset_idx >= len(self.shot_presets):
            return False
        
        preset = self.shot_presets[preset_idx]
        
        # 检查是否是当前玩家的预设
        if preset.for_black != self.is_black_turn:
            return False
        
        # 限制 striker 位置在有效范围内
        min_x = config.BOARD_OFFSET_X + config.BASE_LINE_OFFSET + self.striker.radius
        max_x = config.BOARD_OFFSET_X + config.BOARD_SIZE - config.BASE_LINE_OFFSET - self.striker.radius
        new_x = max(min_x, min(max_x, preset.x))
        
        # 加载位置
        self.striker.set_position_on_base_line(new_x, self.is_black_turn)
        
        # 加载角度
        self.aim_angle = preset.angle
        
        # 加载力度到 input_handler，并同步输入状态到准备完成
        if self.input_handler:
            self.input_handler.power_level = int(preset.power * 100)
            self.input_handler.step = 2  # 直接跳到准备击球
            self.input_handler.position_confirmed = True
            self.input_handler.angle_confirmed = True
        
        # 更新状态到角度已确认
        self.state = config.STATE_ANGLE_CONFIRMED
        
        # 创建临时预设（加载后仍可保存当前设定）
        self.current_temp_preset = ShotPreset(
            name="temp",
            x=new_x,
            angle=self.aim_angle,
            power=preset.power,
            for_black=self.is_black_turn
        )
        
        return True
    
    def delete_shot_preset(self, preset_idx):
        """删除击球预设"""
        if preset_idx < 0 or preset_idx >= len(self.shot_presets):
            return False
        
        preset = self.shot_presets[preset_idx]
        
        # 只能删除当前玩家的预设
        if preset.for_black != self.is_black_turn:
            return False
        
        deleted_name = preset.name
        del self.shot_presets[preset_idx]
        
        # 添加系统消息
        if self.renderer:
            self.renderer.add_chat_message(
                "系统",
                f"{'黑方' if self.is_black_turn else '白方'}删除了预设: {deleted_name}",
                "text",
                False
            )
        
        return True
    
    def get_current_player_presets(self):
        """获取当前玩家的预设列表（带原始索引）"""
        result = []
        for idx, preset in enumerate(self.shot_presets):
            if preset.for_black == self.is_black_turn:
                result.append((idx, preset))
        return result
    
    def can_save_preset(self):
        """检查是否可以保存预设
        
        两种可保存时机（一次性）：
        1. STATE_ANGLE_CONFIRMED：有临时预设且未保存过（current_temp_preset 不为 None）
        2. STATE_SHOOTING/RESOLVING：击球后，未保存过
        """
        if len(self.shot_presets) >= config.SHOT_PRESETS_MAX:
            return False
        
        if self.state == config.STATE_ANGLE_CONFIRMED:
            return self.current_temp_preset is not None  # 有临时预设就可保存
        elif self.state in [config.STATE_SHOOTING, config.STATE_RESOLVING]:
            return not self.has_saved_this_shot
        return False
