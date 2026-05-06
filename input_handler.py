"""输入处理：三步确认流程 - 位置->角度->击球"""
import pygame
import math
import config


class InputHandler:
    """处理游戏输入 - 三步确认"""
    
    def __init__(self, renderer=None):
        self.mouse_pos = (0, 0)
        self.renderer = renderer  # 渲染器引用，用于检测预设按钮点击
        
        # 三步确认状态
        self.step = 0  # 0=选位置, 1=选角度, 2=准备击球
        self.position_confirmed = False
        self.angle_confirmed = False
        self.shot_fired = False
        
        # 力度控制（0-100）
        self.power_level = 50  # 默认50%
        self.is_dragging_power = False  # 是否正在拖动力度滑块
        
        # 力度条区域（与 renderer 同步 - 左侧面板底部）
        import config
        bar_width = config.LEFT_PANEL_WIDTH - 2 * config.PANEL_PADDING
        bar_y = config.WINDOW_HEIGHT - config.POWER_AREA_HEIGHT - config.PANEL_PADDING + 30  # 标题下方
        self.power_bar_rect = pygame.Rect(config.PANEL_PADDING, bar_y, bar_width, 24)
        
    def update(self):
        """更新输入状态"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键
                    # 检查是否点击预设保存按钮（优先级最高）
                    if self.renderer and self.renderer.is_mouse_on_preset_save_btn(event.pos):
                        return "save_preset", None
                    
                    # 检查是否点击预设列表中的某个预设
                    if self.renderer:
                        preset_idx = self.renderer.get_preset_btn_at_pos(event.pos)
                        if preset_idx is not None:
                            return "load_preset", preset_idx
                    
                    # 检查是否点击力度滑块（优先，左侧面板内）
                    if self.power_bar_rect.collidepoint(event.pos):
                        self.is_dragging_power = True
                        # 立即更新力度到点击位置
                        self.power_level = self._get_power_from_mouse(event.pos[0])
                    # 只有在游戏区域内（棋盘区域）的点击才处理游戏逻辑
                    elif self._is_in_game_area(event.pos):
                        # 游戏流程确认
                        if self.step == 0:
                            # 第一步：确认位置
                            self.step = 1
                            self.position_confirmed = True
                            return "confirm_position", event.pos
                        elif self.step == 1:
                            # 第二步：确认角度
                            self.step = 2
                            self.angle_confirmed = True
                            return "confirm_angle", None  # 返回元组格式
                
                elif event.button == 2:  # 中键击球（第三步）
                    # 中键击球只在游戏区域内生效
                    if self._is_in_game_area(event.pos) and self.step == 2 and not self.shot_fired:
                        self.shot_fired = True
                        return "shoot", self._get_shoot_power()
                
                elif event.button == 3:  # 右键返回上一步
                    # 右键回退只在游戏区域内生效
                    if self._is_in_game_area(event.pos):
                        if self.step == 2:
                            # 回到选角度
                            self.step = 1
                            self.angle_confirmed = False
                            return "back_to_angle", None
                        elif self.step == 1:
                            # 回到选位置
                            self.step = 0
                            self.position_confirmed = False
                            return "back_to_position", None
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.is_dragging_power = False
            
            elif event.type == pygame.MOUSEMOTION:
                # 拖动滑块时实时更新力度
                if self.is_dragging_power:
                    self.power_level = self._get_power_from_mouse(event.pos[0])
            
            elif event.type == pygame.MOUSEWHEEL:
                # 交互分区：根据鼠标位置决定滚轮功能
                mouse_pos = pygame.mouse.get_pos()
                
                if self._is_in_right_panel(mouse_pos):
                    # 右侧面板：滚动聊天消息
                    return "scroll_chat", event.y  # 返回滚动方向和数值
                elif self._is_in_left_panel(mouse_pos):
                    # 左侧面板：滚动预设列表
                    if self.renderer:
                        self.renderer.scroll_presets(-event.y)  # 反向滚动，使方向与聊天一致
                else:
                    # 游戏区域：调整力度
                    self.power_level += event.y * 5  # 每次滚轮调整5%
                    self.power_level = max(0, min(100, self.power_level))
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # 空格击球（第三步）- 需要鼠标在棋盘区域
                    mouse_pos = pygame.mouse.get_pos()
                    if (self.step == 2 and not self.shot_fired and 
                        self._is_in_game_area(mouse_pos)):
                        self.shot_fired = True
                        return "shoot", self._get_shoot_power()
                
                elif event.key == pygame.K_ESCAPE:
                    return "quit"
                
                elif event.key == pygame.K_r:
                    return "reset"
                
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    # 增加力度
                    if self.step == 2:
                        self.power_level = min(100, self.power_level + 5)
                
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    # 减少力度
                    if self.step == 2:
                        self.power_level = max(0, self.power_level - 5)
        
        return None
    
    def _is_in_game_area(self, pos):
        """检查位置是否在棋盘游戏区域内（中间区域，不包括左右面板）"""
        x, y = pos
        return (config.LEFT_PANEL_WIDTH <= x <= config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH)
    
    def _is_in_right_panel(self, pos):
        """检查位置是否在右侧面板内"""
        x, y = pos
        return x >= config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH
    
    def _is_in_left_panel(self, pos):
        """检查位置是否在左侧面板内"""
        x, y = pos
        return x < config.LEFT_PANEL_WIDTH
    
    def _get_power_from_mouse(self, mouse_x):
        """根据鼠标X计算力度值"""
        bar_x = self.power_bar_rect.x
        bar_width = self.power_bar_rect.width
        relative_x = mouse_x - bar_x
        ratio = max(0, min(100, (relative_x / bar_width) * 100))
        return ratio
    
    def reset_for_new_turn(self):
        """新回合重置状态"""
        self.step = 0
        self.position_confirmed = False
        self.angle_confirmed = False
        self.shot_fired = False
        self.is_dragging_power = False
        # 力度保持当前值不变，方便玩家沿用
    
    def get_step(self):
        """获取当前步骤 0/1/2"""
        return self.step
    
    def is_position_confirmed(self):
        return self.position_confirmed
    
    def is_angle_confirmed(self):
        return self.angle_confirmed
    
    def can_shoot(self):
        return self.step == 2 and not self.shot_fired
    
    def _get_shoot_power(self):
        """将力度百分比转换为实际力度"""
        ratio = self.power_level / 100.0
        return ratio * config.MAX_POWER
    
    def get_aim_angle(self, from_pos):
        """计算从 striker 到鼠标的角度"""
        dx = self.mouse_pos[0] - from_pos[0]
        dy = self.mouse_pos[1] - from_pos[1]
        return math.atan2(dy, dx)
    
    def get_power_ratio(self):
        """获取当前力度百分比 0-1"""
        return self.power_level / 100.0
