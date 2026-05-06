"""游戏渲染器"""
import pygame
import math
import config


class Renderer:
    """负责所有渲染"""
    
    def __init__(self, screen):
        self.screen = screen
        # 加载字体（支持中文）
        try:
            if config.FONT_PATH:
                self.font = pygame.font.Font(config.FONT_PATH, config.FONT_SIZE)
                self.big_font = pygame.font.Font(config.FONT_PATH, config.FONT_SIZE_LARGE)
                self.small_font = pygame.font.Font(config.FONT_PATH, 20)
            else:
                # 尝试加载系统默认中文字体
                self.font = pygame.font.SysFont("simhei", config.FONT_SIZE)
                self.big_font = pygame.font.SysFont("simhei", config.FONT_SIZE_LARGE)
                self.small_font = pygame.font.SysFont("simhei", 20)
        except:
            # 回退到默认字体
            self.font = pygame.font.Font(None, 36)
            self.big_font = pygame.font.Font(None, 72)
            self.small_font = pygame.font.Font(None, 24)
        
        # 力度条配置（常显滑块）
        self.power_bar_rect = pygame.Rect(30, 450, 240, 30)
        self.power_slider_radius = 12
        self.is_dragging_power = False  # 是否正在拖动力度滑块
        
        # 聊天系统数据
        self.chat_target = 0  # 0=全员, 1=队友
        self.chat_messages = []  # 消息列表
        self.chat_input_text = ""  # 当前输入文本
        self.chat_scroll_offset = 0  # 滚动偏移
        
        # 入袋反馈效果列表 [(x, y, start_time, piece_type), ...]
        self.pocket_feedbacks = []
        
        # 出界反馈效果列表 [(x, y, start_time, piece_type), ...]
        self.out_of_bounds_feedbacks = []
        
        # 游戏对象引用（用于访问预设等游戏状态）
        self.game = None
        
        # 预设区域滚动偏移
        self.preset_scroll_offset = 0
    
    def clear(self):
        """清屏 - 三栏布局"""
        # 主背景
        self.screen.fill(config.COLOR_UI_BG)
        
        # 左侧面板背景
        left_rect = pygame.Rect(0, 0, config.LEFT_PANEL_WIDTH, config.WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, config.COLOR_UI_BG, left_rect)
        
        # 右侧面板背景
        right_rect = pygame.Rect(config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH, 0, 
                                 config.RIGHT_PANEL_WIDTH, config.WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, config.COLOR_UI_BG, right_rect)
        
        # 中心游戏区域背景（木纹色）
        center_rect = pygame.Rect(config.LEFT_PANEL_WIDTH, 0, 
                               config.CENTER_AREA_WIDTH, config.WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, config.COLOR_BACKGROUND, center_rect)
        
        # 左分隔线
        pygame.draw.line(
            self.screen, (80, 80, 80),
            (config.LEFT_PANEL_WIDTH, 0),
            (config.LEFT_PANEL_WIDTH, config.WINDOW_HEIGHT), 3
        )
        
        # 右分隔线
        pygame.draw.line(
            self.screen, (80, 80, 80),
            (config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH, 0),
            (config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH, config.WINDOW_HEIGHT), 3
        )
    
    def draw_board(self):
        """绘制棋盘 - 增强视觉效果"""
        ox, oy = config.BOARD_OFFSET_X, config.BOARD_OFFSET_Y
        size = config.BOARD_SIZE
        
        # 外边框阴影（立体效果）
        shadow_rect = pygame.Rect(ox - 8, oy - 8, size + 16, size + 16)
        pygame.draw.rect(self.screen, (60, 40, 20), shadow_rect, border_radius=15)
        
        # 外边框
        outer_rect = pygame.Rect(ox - 10, oy - 10, size + 20, size + 20)
        pygame.draw.rect(self.screen, config.COLOR_BOARD_BORDER, outer_rect, border_radius=15)
        pygame.draw.rect(self.screen, (80, 50, 30), outer_rect, 3, border_radius=15)  # 边框高光
        
        # 棋盘主体
        board_rect = pygame.Rect(ox, oy, size, size)
        pygame.draw.rect(self.screen, config.COLOR_BOARD, board_rect, border_radius=10)
        
        # 棋盘内圈（细边框增加层次）
        inner_rect = pygame.Rect(ox + 15, oy + 15, size - 30, size - 30)
        pygame.draw.rect(self.screen, config.COLOR_CENTER_CIRCLE, inner_rect, 2, border_radius=8)
        
        # 绘制装饰线
        self._draw_decorative_lines()
    
    def _draw_decorative_lines(self):
        """绘制装饰线和圆圈 - 以棋盘为参考系"""
        # 棋盘中心点（相对于窗口的绝对坐标）
        center_x = config.BOARD_OFFSET_X + config.BOARD_SIZE // 2
        center_y = config.BOARD_OFFSET_Y + config.BOARD_SIZE // 2
        
        # 中央圆圈（外层）
        pygame.draw.circle(
            self.screen,
            config.COLOR_CENTER_CIRCLE,
            (center_x, center_y),
            config.CENTER_CIRCLE_RADIUS,
            3
        )
        
        # 中央小圆圈（皇后初始位置标记）
        pygame.draw.circle(
            self.screen,
            config.COLOR_CENTER_CIRCLE,
            (center_x, center_y),
            config.CENTER_INNER_RADIUS,
            2
        )
        
        # 基准线（base lines）
        left = config.BOARD_OFFSET_X + config.BASE_LINE_OFFSET
        right = config.BOARD_OFFSET_X + config.BOARD_SIZE - config.BASE_LINE_OFFSET
        top_y = config.BOARD_OFFSET_Y + config.BASE_LINE_OFFSET
        bottom_y = config.BOARD_OFFSET_Y + config.BOARD_SIZE - config.BASE_LINE_OFFSET
        
        # 上下基准线
        pygame.draw.line(self.screen, config.COLOR_BASE_LINE, (left, top_y), (right, top_y), 3)
        pygame.draw.line(self.screen, config.COLOR_BASE_LINE, (left, bottom_y), (right, bottom_y), 3)
        
        # 左右基准线（与上下线端点对齐，形成完整正方形）
        pygame.draw.line(self.screen, config.COLOR_BASE_LINE, (left, top_y), (left, bottom_y), 3)
        pygame.draw.line(self.screen, config.COLOR_BASE_LINE, (right, top_y), (right, bottom_y), 3)
        
        # 箭头指示双方方向（相对于棋盘中心）
        arrow_size = 15
        # 黑方箭头（向上，指向棋盘中心）
        pygame.draw.polygon(self.screen, config.COLOR_BASE_LINE, [
            (center_x, bottom_y - 20),
            (center_x - arrow_size, bottom_y - 5),
            (center_x + arrow_size, bottom_y - 5),
        ])
        # 白方箭头（向下，指向棋盘中心）
        pygame.draw.polygon(self.screen, config.COLOR_BASE_LINE, [
            (center_x, top_y + 20),
            (center_x - arrow_size, top_y + 5),
            (center_x + arrow_size, top_y + 5),
        ])
        
        # 左右基准线箭头（棕色三角形，指向中心）
        side_arrow_size = 12
        # 左方箭头（向右，指向棋盘中心）
        left_arrow_y = center_y
        pygame.draw.polygon(self.screen, config.COLOR_BASE_LINE, [
            (left + 20, left_arrow_y),
            (left + 5, left_arrow_y - side_arrow_size),
            (left + 5, left_arrow_y + side_arrow_size),
        ])
        # 右方箭头（向左，指向棋盘中心）
        pygame.draw.polygon(self.screen, config.COLOR_BASE_LINE, [
            (right - 20, left_arrow_y),
            (right - 5, left_arrow_y - side_arrow_size),
            (right - 5, left_arrow_y + side_arrow_size),
        ])
    
    def draw_pockets(self, pockets):
        """绘制口袋 - 增强立体深度感"""
        for pocket in pockets:
            x, y = int(pocket.x), int(pocket.y)
            r = pocket.radius
            
            # 外圈阴影（深度效果）
            pygame.draw.circle(self.screen, (0, 0, 0), (x + 2, y + 2), r)
            
            # 外圈边框
            pygame.draw.circle(self.screen, (40, 40, 40), (x, y), r)
            pygame.draw.circle(self.screen, (60, 60, 60), (x, y), r - 1, 2)
            
            # 内部渐变（模拟深度）
            pygame.draw.circle(self.screen, (10, 10, 10), (x, y), r - 3)
            pygame.draw.circle(self.screen, config.COLOR_POCKET, (x, y), r - 6)
            
            # 内部小高光（模拟反光）
            pygame.draw.circle(self.screen, (40, 40, 40), (x - r//3, y - r//3), r//4)
    
    def draw_piece(self, piece):
        """绘制单个棋子 - 增强抗锯齿和立体效果"""
        if piece.pocketed:
            return
        
        pos = piece.body.position
        radius = piece.get_display_radius()
        color = piece.get_color()
        x, y = int(pos.x), int(pos.y)
        
        # 阴影（增强立体感）
        shadow_offset = 3
        pygame.draw.circle(self.screen, (0, 0, 0, 80), (x + shadow_offset, y + shadow_offset), radius)
        
        # 棋子主体（带边框增强边缘清晰度）
        pygame.draw.circle(self.screen, color, (x, y), radius)
        
        # 内圈渐变（模拟球面光泽）
        highlight_radius = max(4, radius // 2)
        highlight_color = tuple(min(255, c + 40) for c in color)
        pygame.draw.circle(self.screen, highlight_color, (x - 2, y - 2), highlight_radius)
        
        # 小高光点
        pygame.draw.circle(self.screen, (255, 255, 255, 200), (x - 4, y - 4), max(2, radius // 5))
        
        # 边框（抗锯齿边缘）
        pygame.draw.circle(self.screen, (80, 80, 80), (x, y), radius, 1)
        pygame.draw.circle(self.screen, (120, 120, 120), (x, y), radius - 1, 1)
    
    def draw_striker(self, striker):
        """绘制击球器 - 增强视觉效果"""
        pos = striker.get_position()
        radius = striker.radius
        x, y = int(pos.x), int(pos.y)
        
        # 阴影
        pygame.draw.circle(self.screen, (0, 0, 0, 100), (x + 3, y + 3), radius)
        
        # 主体渐变（从外到内）
        pygame.draw.circle(self.screen, (120, 120, 120), (x, y), radius)  # 外圈
        pygame.draw.circle(self.screen, config.COLOR_STRIKER, (x, y), radius - 2)
        pygame.draw.circle(self.screen, (180, 180, 180), (x, y), radius - 6)  # 内圈亮部
        
        # 中心点（瞄准参考）
        pygame.draw.circle(self.screen, (100, 100, 100), (x, y), 4)
        pygame.draw.circle(self.screen, (220, 220, 220), (x, y), 2)
        
        # 外边框
        pygame.draw.circle(self.screen, (60, 60, 60), (x, y), radius, 2)
        pygame.draw.circle(self.screen, (100, 100, 100), (x, y), radius - 1, 1)
    
    def draw_aim_line(self, striker_pos, angle, power_ratio=0):
        """绘制瞄准线"""
        line_length = 150 + power_ratio * 100
        end_x = striker_pos[0] + math.cos(angle) * line_length
        end_y = striker_pos[1] + math.sin(angle) * line_length
        
        # 虚线效果
        start = pygame.math.Vector2(striker_pos)
        end = pygame.math.Vector2(end_x, end_y)
        direction = end - start
        if direction.length() > 0:
            direction = direction.normalize()
        
        # 绘制虚线段
        dash_length = 10
        gap_length = 5
        current = start.copy()
        is_dash = True
        
        while (current - start).length() < line_length:
            if is_dash:
                segment_end = current + direction * dash_length
                if (segment_end - start).length() > line_length:
                    segment_end = start + direction * line_length
                pygame.draw.line(
                    self.screen,
                    (255, 255, 0),
                    (int(current.x), int(current.y)),
                    (int(segment_end.x), int(segment_end.y)),
                    3
                )
                current = segment_end
            else:
                current = current + direction * gap_length
            is_dash = not is_dash
        
        # 绘制箭头
        arrow_size = 10
        pygame.draw.polygon(self.screen, (255, 255, 0), [
            (int(end_x), int(end_y)),
            (int(end_x - arrow_size * math.cos(angle - 0.5)), int(end_y - arrow_size * math.sin(angle - 0.5))),
            (int(end_x - arrow_size * math.cos(angle + 0.5)), int(end_y - arrow_size * math.sin(angle + 0.5))),
        ])
    
    def draw_power_bar(self, power_ratio):
        """绘制可拖动滑块力度条（常显）"""
        bar_x = self.power_bar_rect.x
        bar_y = self.power_bar_rect.y
        bar_width = self.power_bar_rect.width
        bar_height = self.power_bar_rect.height
        
        # 标题
        title = self.font.render("击球力度 (拖动调整)", True, (200, 200, 200))
        self.screen.blit(title, (bar_x, bar_y - 40))
        
        # 背景
        pygame.draw.rect(
            self.screen,
            (60, 60, 60),
            self.power_bar_rect,
            border_radius=5
        )
        
        # 进度填充（渐变色）
        if power_ratio > 0:
            r = int(255 * power_ratio)
            g = int(255 * (1 - power_ratio))
            b = 0
            color = (r, g, b)
            
            fill_width = int(bar_width * power_ratio)
            pygame.draw.rect(
                self.screen,
                color,
                (bar_x, bar_y, fill_width, bar_height),
                border_radius=5
            )
        
        # 边框
        pygame.draw.rect(
            self.screen,
            (180, 180, 180),
            self.power_bar_rect,
            2,
            border_radius=5
        )
        
        # 滑块（可拖动）
        slider_x = bar_x + int(bar_width * power_ratio)
        slider_y = bar_y + bar_height // 2
        pygame.draw.circle(
            self.screen,
            (255, 255, 255),
            (slider_x, slider_y),
            self.power_slider_radius
        )
        pygame.draw.circle(
            self.screen,
            (100, 100, 100),
            (slider_x, slider_y),
            self.power_slider_radius,
            2
        )
        
        # 百分比文字
        percent_text = self.font.render(f"{int(power_ratio * 100)}%", True, (255, 255, 255))
        self.screen.blit(percent_text, (bar_x + bar_width // 2 - 25, bar_y + bar_height + 15))
        
        # 刻度标记
        for i in range(5):
            mark_x = bar_x + (bar_width * i // 4)
            pygame.draw.line(self.screen, (150, 150, 150), 
                           (mark_x, bar_y + bar_height), 
                           (mark_x, bar_y + bar_height + 5), 2)
    
    def get_power_from_mouse(self, mouse_x):
        """根据鼠标X坐标计算力度值"""
        bar_x = self.power_bar_rect.x
        bar_width = self.power_bar_rect.width
        relative_x = mouse_x - bar_x
        ratio = max(0, min(1, relative_x / bar_width))
        return ratio
    
    def is_mouse_on_power_slider(self, mouse_pos):
        """检查鼠标是否在力度滑块上"""
        return self.power_bar_rect.collidepoint(mouse_pos)
    
    def is_mouse_on_preset_save_btn(self, mouse_pos):
        """检查鼠标是否在预设保存按钮上"""
        if hasattr(self, 'preset_save_btn_rect') and self.preset_save_btn_rect is not None:
            return self.preset_save_btn_rect.collidepoint(mouse_pos)
        return False
    
    def get_preset_btn_at_pos(self, mouse_pos):
        """获取鼠标位置下的预设按钮索引，如果没有返回 None"""
        if hasattr(self, 'preset_btn_rects'):
            for idx, btn_rect, preset in self.preset_btn_rects:
                if btn_rect.collidepoint(mouse_pos):
                    return idx
        return None
    
    def scroll_presets(self, amount):
        """滚动预设列表"""
        if not self.game:
            return
        
        current_presets = self.game.get_current_player_presets()
        total = len(current_presets)
        
        if total > 0:
            self.preset_scroll_offset = max(0, min(self.preset_scroll_offset + amount, total - 1))
    
    def draw_ui(self, is_black_turn, black_remaining, white_remaining,
                game_over, winner=None, game_state="waiting", power_ratio=0, game=None):
        """绘制UI信息在左侧面板 - HTML流式布局"""
        self.game = game  # 保存游戏对象引用
        self._draw_left_panel(is_black_turn, black_remaining, white_remaining,
                             game_over, winner, game_state, power_ratio)
        self._draw_right_panel()
    
    def _draw_left_panel(self, is_black_turn, black_remaining, white_remaining,
                         game_over, winner, game_state, power_ratio):
        """左侧面板 - 流式布局"""
        import pygame
        x = config.PANEL_PADDING
        y = config.PANEL_PADDING
        width = config.LEFT_PANEL_WIDTH - 2 * config.PANEL_PADDING
        
        # 1. 标题区（固定顶部）
        title = self.big_font.render("Carrom", True, config.COLOR_UI_ACCENT)
        self.screen.blit(title, (x, y))
        y += config.TITLE_HEIGHT
        
        # 2. 操作说明区（标题下方）
        hints = [
            "操作说明:",
            "① 左键点击棋盘选位置",
            "② 左键点击棋盘选角度",
            "③ 中键或空格击球",
            "右键 - 返回上一步  R - 重置"
        ]
        hint_colors = [
            config.COLOR_UI_TEXT_SECONDARY,
            (200, 200, 200), (200, 200, 200), (200, 200, 200),
            (150, 150, 150)
        ]
        for i, hint in enumerate(hints):
            color = hint_colors[i] if i < len(hint_colors) else (200, 200, 200)
            text = self.small_font.render(hint, True, color)
            self.screen.blit(text, (x, y + i * 22))
        y += config.HINTS_HEIGHT + config.SECTION_GAP
        
        # 分隔线
        pygame.draw.line(self.screen, (80, 80, 80), (x, y - config.SECTION_GAP//2), 
                        (x + width, y - config.SECTION_GAP//2), 1)
        
        # 3. 对局信息区
        # 当前回合（带徽章）
        turn_text = "黑方回合" if is_black_turn else "白方回合"
        turn_color = config.COLOR_TEXT_ON_BLACK if is_black_turn else config.COLOR_TEXT_ON_WHITE
        badge_color = config.COLOR_BADGE_BLACK if is_black_turn else config.COLOR_BADGE_WHITE
        
        # 绘制回合徽章
        badge_rect = pygame.Rect(x, y, 120, 36)
        pygame.draw.rect(self.screen, badge_color, badge_rect, border_radius=18)
        pygame.draw.rect(self.screen, config.COLOR_UI_ACCENT, badge_rect, 2, border_radius=18)
        text = self.font.render(turn_text, True, turn_color)
        text_rect = text.get_rect(center=badge_rect.center)
        self.screen.blit(text, text_rect)
        y += 50
        
        # 剩余棋子（反色徽章设计，避免黑字融入背景）
        label = self.font.render("剩余棋子", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(label, (x, y))
        y += 35
        
        # 黑棋子 - 白字黑底徽章
        black_label = self.small_font.render("黑棋:", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(black_label, (x, y + 5))
        black_badge = pygame.Rect(x + 45, y, 80, 32)
        pygame.draw.rect(self.screen, config.COLOR_BADGE_BLACK, black_badge, border_radius=16)
        pygame.draw.rect(self.screen, (100, 100, 100), black_badge, 1, border_radius=16)
        black_text = self.font.render(f"{black_remaining}", True, config.COLOR_TEXT_ON_BLACK)
        self.screen.blit(black_text, (x + 45 + 30, y + 2))
        y += 42
        
        # 白棋子 - 黑字白底徽章
        white_label = self.small_font.render("白棋:", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(white_label, (x, y + 5))
        white_badge = pygame.Rect(x + 45, y, 80, 32)
        pygame.draw.rect(self.screen, config.COLOR_BADGE_WHITE, white_badge, border_radius=16)
        pygame.draw.rect(self.screen, (100, 100, 100), white_badge, 1, border_radius=16)
        white_text = self.font.render(f"{white_remaining}", True, config.COLOR_TEXT_ON_WHITE)
        self.screen.blit(white_text, (x + 45 + 30, y + 2))
        y += config.INFO_HEIGHT - 50
        
        # 分隔线
        pygame.draw.line(self.screen, (80, 80, 80), (x, y), (x + width, y), 1)
        y += config.SECTION_GAP
        
        # 4. 游戏状态区（确保不超出面板）
        mouse_pos = pygame.mouse.get_pos()
        mouse_in_game_area = (config.LEFT_PANEL_WIDTH <= mouse_pos[0] <= 
                             config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH)
        
        state_texts = {
            "waiting_striker": "选择位置...",
            "position_confirmed": "✓ 选角度",
            "angle_confirmed": "✓ 准备击球",
            "shooting": "击球中...",
            "resolving": "结算中...",
        }
        state_text = state_texts.get(game_state, "等待中...")
        
        # 当鼠标不在棋盘区域且处于准备击球状态时，显示等待提示
        if game_state == "angle_confirmed" and not mouse_in_game_area:
            state_text = "等待（移入棋盘）"
        
        label = self.font.render("当前状态", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(label, (x, y))
        y += 30
        
        # 状态文字（截断确保不溢出）
        max_text_width = width - 10
        state_color = (100, 255, 100) if '✓' in state_text else (255, 200, 100)
        text = self.font.render(state_text, True, state_color)
        # 如果文字太宽，截断显示
        if text.get_width() > max_text_width:
            text = self.small_font.render(state_text, True, state_color)
        self.screen.blit(text, (x, y))
        y += config.STATE_HEIGHT
        
        # 分隔线
        pygame.draw.line(self.screen, (80, 80, 80), (x, y - config.SECTION_GAP//2), 
                        (x + width, y - config.SECTION_GAP//2), 1)
        
        # 5. 击球预设区域
        presets_y = y
        presets_height = config.WINDOW_HEIGHT - config.POWER_AREA_HEIGHT - config.PANEL_PADDING - y - 20
        self._draw_presets_area(x, presets_y, width, presets_height)
        
        # 6. 力度条（固定在左下角）
        power_y = config.WINDOW_HEIGHT - config.POWER_AREA_HEIGHT - config.PANEL_PADDING
        self._draw_power_bar_fixed(power_ratio, x, power_y, width)
        
        # 游戏结束遮罩（覆盖中心区域）
        if game_over and winner:
            overlay = pygame.Surface((config.CENTER_AREA_WIDTH, config.WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (config.LEFT_PANEL_WIDTH, 0))
            
            win_text = f"{'黑方' if winner == 'black' else '白方'}获胜!"
            text = self.big_font.render(win_text, True, (255, 215, 0))
            center_x = config.LEFT_PANEL_WIDTH + config.CENTER_AREA_WIDTH // 2
            text_rect = text.get_rect(center=(center_x, config.WINDOW_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            
            hint = self.font.render("按 R 重新开始", True, (255, 255, 255))
            hint_rect = hint.get_rect(center=(center_x, config.WINDOW_HEIGHT // 2 + 60))
            self.screen.blit(hint, hint_rect)
    
    def _draw_power_bar_fixed(self, power_ratio, x, y, width):
        """左侧面板底部固定的力度条"""
        bar_height = 24
        
        # 标题
        title = self.font.render("击球力度", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(title, (x, y))
        y += 30
        
        # 背景
        bar_rect = pygame.Rect(x, y, width, bar_height)
        pygame.draw.rect(self.screen, (60, 60, 60), bar_rect, border_radius=12)
        
        # 进度填充（渐变色）
        if power_ratio > 0:
            r = int(255 * power_ratio)
            g = int(255 * (1 - power_ratio))
            color = (r, g, 0)
            fill_width = int(width * power_ratio)
            fill_rect = pygame.Rect(x, y, fill_width, bar_height)
            pygame.draw.rect(self.screen, color, fill_rect, border_radius=12)
        
        # 边框
        pygame.draw.rect(self.screen, (150, 150, 150), bar_rect, 2, border_radius=12)
        
        # 滑块
        slider_x = x + int(width * power_ratio)
        pygame.draw.circle(self.screen, (255, 255, 255), (slider_x, y + bar_height//2), 10)
        pygame.draw.circle(self.screen, (100, 100, 100), (slider_x, y + bar_height//2), 10, 2)
        
        # 百分比
        percent = self.font.render(f"{int(power_ratio * 100)}%", True, (255, 255, 255))
        self.screen.blit(percent, (x + width//2 - 20, y + bar_height + 8))
    
    def _draw_presets_area(self, x, y, width, height):
        """绘制击球预设区域"""
        import pygame
        
        # 检查是否在击球中（此时禁用预设交互）
        is_shooting = False
        if self.game and self.game.state == config.STATE_SHOOTING:
            is_shooting = True
        
        # 标题
        title = self.font.render("击球预设", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(title, (x, y))
        y += 30
        
        # 保存按钮
        can_save = False
        if self.game:
            can_save = self.game.can_save_preset()
        
        save_btn_rect = pygame.Rect(x, y, width, 32)
        save_btn_color = config.COLOR_UI_ACCENT if can_save else (60, 60, 60)
        pygame.draw.rect(self.screen, save_btn_color, save_btn_rect, border_radius=6)
        if not can_save:
            pygame.draw.rect(self.screen, (80, 80, 80), save_btn_rect, 1, border_radius=6)
        
        # 根据状态显示不同提示文字
        if is_shooting:
            save_text_str = "击球进行中..."
        elif can_save:
            save_text_str = "+ 保存当前设定"
        else:
            save_text_str = "保存(需准备/击球)"
        
        save_text = self.small_font.render(save_text_str, True, 
                                          (30, 30, 30) if can_save else (150, 150, 150))
        text_rect = save_text.get_rect(center=save_btn_rect.center)
        self.screen.blit(save_text, text_rect)
        
        # 存储保存按钮位置供点击检测（击球时不存储，防止点击）
        if not is_shooting:
            self.preset_save_btn_rect = save_btn_rect
        else:
            self.preset_save_btn_rect = None
        
        y += 42
        
        # 预设列表区域
        list_height = height - 72  # 减去标题和保存按钮的高度
        if list_height < 50:
            return
        
        # 背景
        list_rect = pygame.Rect(x, y, width, list_height)
        pygame.draw.rect(self.screen, (40, 40, 40), list_rect, border_radius=6)
        pygame.draw.rect(self.screen, (60, 60, 60), list_rect, 1, border_radius=6)
        
        # 击球时添加半透明遮罩表示禁用
        if is_shooting:
            overlay = pygame.Surface((width, list_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))  # 半透明黑色
            self.screen.blit(overlay, (x, y))
            # 显示提示文字
            hint = self.small_font.render("击球中不可用", True, (200, 200, 200))
            hint_rect = hint.get_rect(center=(x + width//2, y + list_height//2))
            self.screen.blit(hint, hint_rect)
            return  # 击球时不绘制预设按钮
        
        # 设置裁剪区域
        clip_rect = self.screen.get_clip()
        self.screen.set_clip(list_rect)
        
        # 获取当前玩家的预设
        current_presets = []
        if self.game:
            current_presets = self.game.get_current_player_presets()
        
        # 存储预设按钮位置供点击检测
        self.preset_btn_rects = []
        
        # 初始化 max_visible（在空列表情况下默认为0）
        max_visible = 0
        
        if not current_presets:
            # 空状态提示
            empty_text = self.small_font.render("暂无预设", True, (100, 100, 100))
            empty_rect = empty_text.get_rect(center=(x + width//2, y + list_height//2))
            self.screen.blit(empty_text, empty_rect)
        else:
            # 绘制预设按钮
            btn_height = config.SHOT_PRESET_HEIGHT
            gap = 5
            max_visible = int(list_height / (btn_height + gap))
            
            # 计算可见范围
            total_presets = len(current_presets)
            start_idx = min(self.preset_scroll_offset, max(0, total_presets - max_visible))
            end_idx = min(start_idx + max_visible, total_presets)
            
            btn_y = y + 5
            for i in range(start_idx, end_idx):
                idx, preset = current_presets[i]
                
                btn_rect = pygame.Rect(x + 5, btn_y, width - 10, btn_height)
                self.preset_btn_rects.append((idx, btn_rect, preset))
                
                # 按钮背景
                pygame.draw.rect(self.screen, (50, 50, 50), btn_rect, border_radius=4)
                pygame.draw.rect(self.screen, (80, 80, 80), btn_rect, 1, border_radius=4)
                
                # 预设名称
                name_text = self.small_font.render(preset.name, True, (200, 200, 200))
                self.screen.blit(name_text, (btn_rect.x + 8, btn_rect.y + 6))
                
                # 力度百分比（右侧）
                power_text = self.small_font.render(f"{int(preset.power * 100)}%", True, 
                                                   (150, 150, 150))
                self.screen.blit(power_text, (btn_rect.right - power_text.get_width() - 8, 
                                             btn_rect.y + 6))
                
                btn_y += btn_height + gap
            
            # 滚动条指示器（如果预设过多）
            if len(current_presets) > max_visible:
                total = len(current_presets)
                bar_height = list_height * max_visible // total
                bar_pos = y + (list_height - bar_height) * self.preset_scroll_offset // max(1, total - max_visible)
                pygame.draw.rect(self.screen, (80, 80, 80), 
                               (x + width - 4, y + bar_pos, 3, bar_height), border_radius=2)
        
        # 恢复裁剪区域（无论是否有预设都要执行）
        self.screen.set_clip(clip_rect)
    
    def _draw_right_panel(self):
        """右侧面板 - 完整聊天面板（HTML式流式布局）"""
        import pygame
        x = config.WINDOW_WIDTH - config.RIGHT_PANEL_WIDTH + config.PANEL_PADDING
        y = config.PANEL_PADDING
        width = config.RIGHT_PANEL_WIDTH - 2 * config.PANEL_PADDING
        panel_bottom = config.WINDOW_HEIGHT - config.PANEL_PADDING
        
        # 1. 聊天对象切换栏（顶部固定）
        self._draw_chat_target_switcher(x, y, width)
        y += config.CHAT_SWITCHER_HEIGHT
        
        # 2. 标题显示当前聊天对象（使用中等字体避免溢出）
        targets = ["全员", "队友"]
        current_target = targets[self.chat_target] if self.chat_target < len(targets) else "聊天"
        title = self.font.render(f"与 {current_target} 聊天中", True, config.COLOR_UI_ACCENT)
        self.screen.blit(title, (x, y + 5))
        y += config.CHAT_TITLE_HEIGHT - 15
        
        # 计算聊天区域高度（流式布局：剩余空间自适应，无表情栏所以更高）
        input_area_height = config.CHAT_INPUT_HEIGHT + 10
        available_height = panel_bottom - y - input_area_height - 10
        chat_area_height = max(100, available_height)
        
        # 3. 聊天消息区域（可滚动，中间自适应，扩宽）
        chat_rect = pygame.Rect(x, y, width, chat_area_height)
        self._draw_chat_messages(x, y, width, chat_area_height)
        y += chat_area_height + 10
        
        # 4. 输入区域（底部固定）
        self._draw_chat_input_area(x, y, width)
    
    def _draw_chat_target_switcher(self, x, y, width):
        """绘制聊天对象切换栏"""
        # 标签
        label = self.small_font.render("发送至:", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(label, (x, y + 3))
        
        # 切换按钮区域
        btn_y = y + 22
        targets = ["全员", "队友"]
        btn_width = (width - 10) // 2
        
        for i, target in enumerate(targets):
            btn_x = x + i * (btn_width + 5)
            btn_rect = pygame.Rect(btn_x, btn_y, btn_width, 28)
            
            # 选中状态高亮
            is_selected = (self.chat_target == i)
            bg_color = config.COLOR_UI_ACCENT if is_selected else (50, 50, 50)
            text_color = (30, 30, 30) if is_selected else config.COLOR_UI_TEXT
            
            pygame.draw.rect(self.screen, bg_color, btn_rect, border_radius=6)
            if not is_selected:
                pygame.draw.rect(self.screen, (80, 80, 80), btn_rect, 1, border_radius=6)
            
            text = self.small_font.render(target, True, text_color)
            text_rect = text.get_rect(center=btn_rect.center)
            self.screen.blit(text, text_rect)
    
    def _draw_chat_messages(self, x, y, width, height):
        """绘制聊天消息列表（带裁剪，防止溢出）"""
        import pygame
        
        # 消息区域背景
        msg_area_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, (30, 30, 30), msg_area_rect, border_radius=8)
        pygame.draw.rect(self.screen, (60, 60, 60), msg_area_rect, 1, border_radius=8)
        
        # 设置裁剪区域（确保消息不溢出）
        clip_rect = self.screen.get_clip()
        self.screen.set_clip(msg_area_rect)
        
        # 计算可用消息数
        line_height = 22
        max_visible = int(height / line_height)
        
        # 计算起始索引（基于滚动偏移）
        total_messages = len(self.chat_messages)
        start_idx = max(0, total_messages - max_visible - self.chat_scroll_offset)
        end_idx = min(total_messages, start_idx + max_visible)
        
        # 绘制消息
        msg_y = y + height - 10  # 从底部向上绘制
        for i in range(end_idx - 1, start_idx - 1, -1):
            msg = self.chat_messages[i]
            msg_y = self._draw_single_message(msg, x, msg_y, width)
            if msg_y < y:
                break
        
        # 恢复裁剪
        self.screen.set_clip(clip_rect)
        
        # 滚动条指示器（如果有更多消息）
        if total_messages > max_visible:
            bar_height = height * max_visible // total_messages
            bar_pos = y + (height - bar_height) * self.chat_scroll_offset // max(1, total_messages - max_visible)
            pygame.draw.rect(self.screen, (80, 80, 80), 
                           (x + width - 4, bar_pos, 3, bar_height), border_radius=2)
    
    def _draw_single_message(self, msg, area_x, bottom_y, area_width):
        """绘制单条消息，返回新的底部y坐标"""
        import pygame
        
        is_self = msg.get('is_self', False)
        msg_type = msg.get('type', 'text')
        content = msg.get('content', '')
        sender = msg.get('sender', 'Unknown')
        
        padding = config.CHAT_MESSAGE_PADDING
        max_width = min(config.CHAT_MAX_MESSAGE_WIDTH, area_width - 20)
        
        # 计算消息尺寸
        if msg_type == 'sticker':
            content_surface = self.font.render(content, True, (255, 255, 255))
            msg_width = content_surface.get_width() + padding * 2
            msg_height = max(36, content_surface.get_height() + padding * 2)  # 最小高度确保不拥挤
        else:
            # 文本消息需要换行处理
            words = []
            for word in content:
                test_surface = self.small_font.render(word, True, (255, 255, 255))
                words.append((word, test_surface.get_width()))
            
            lines = []
            current_line = ""
            current_width = 0
            for word, w_width in words:
                if current_width + w_width > max_width - padding * 2 and current_line:
                    lines.append(current_line)
                    current_line = word
                    current_width = w_width
                else:
                    current_line += word
                    current_width += w_width
            if current_line:
                lines.append(current_line)
            
            if not lines:
                lines = [content]
            
            line_height = 18
            msg_height = len(lines) * line_height + padding * 2 + 16  # +16 for sender name
            msg_width = min(max_width, max([self.small_font.render(line, True, (255, 255, 255)).get_width() for line in lines]) + padding * 2)
        
        # 确定位置（自己发的在右，他人在左）
        if is_self:
            msg_x = area_x + area_width - msg_width - 10
        else:
            msg_x = area_x + 10
        
        msg_y = bottom_y - msg_height
        
        # 绘制消息背景
        bg_color = config.COLOR_CHAT_SELF_BG if is_self else config.COLOR_CHAT_OTHER_BG
        msg_rect = pygame.Rect(msg_x, msg_y, msg_width, msg_height)
        pygame.draw.rect(self.screen, bg_color, msg_rect, border_radius=10)
        
        # 绘制发送者名称（小字，顶部）
        if msg_type == 'text':
            name_color = (200, 200, 255) if is_self else (180, 180, 180)
            name_surface = self.small_font.render(sender, True, name_color)
            self.screen.blit(name_surface, (msg_x + padding, msg_y + 3))
        
        # 绘制内容
        if msg_type == 'sticker':
            # 贴纸使用中等字体，避免溢出
            sticker_surface = self.font.render(content, True, (255, 255, 255))
            sticker_rect = sticker_surface.get_rect(center=(msg_x + msg_width//2, msg_y + msg_height//2 + 5))
            self.screen.blit(sticker_surface, sticker_rect)
        else:
            line_height = 18
            text_y = msg_y + 16 + padding
            for line in lines:
                text_surface = self.small_font.render(line, True, (255, 255, 255))
                self.screen.blit(text_surface, (msg_x + padding, text_y))
                text_y += line_height
        
        return msg_y - 5  # 下一条消息的位置（间隔5px）
    
    def _draw_chat_input_area(self, x, y, width):
        """绘制聊天输入区域"""
        import pygame
        
        # 输入框背景
        input_width = width - config.CHAT_SEND_BTN_WIDTH - 10
        input_rect = pygame.Rect(x, y, input_width, config.CHAT_INPUT_HEIGHT)
        pygame.draw.rect(self.screen, config.COLOR_CHAT_INPUT_BG, input_rect, border_radius=6)
        pygame.draw.rect(self.screen, (100, 100, 100), input_rect, 1, border_radius=6)
        
        # 输入文本（裁剪显示）
        if self.chat_input_text:
            text_surface = self.font.render(self.chat_input_text, True, (255, 255, 255))
            # 如果文本太长，裁剪
            if text_surface.get_width() > input_width - 20:
                visible_text = self._truncate_text_to_width(self.chat_input_text, input_width - 20)
                text_surface = self.font.render(visible_text + "...", True, (255, 255, 255))
            self.screen.blit(text_surface, (x + 8, y + 6))
        else:
            # 占位符
            placeholder = self.small_font.render("输入消息...", True, (120, 120, 120))
            self.screen.blit(placeholder, (x + 8, y + 10))
        
        # 发送按钮
        btn_x = x + input_width + 10
        btn_rect = pygame.Rect(btn_x, y, config.CHAT_SEND_BTN_WIDTH, config.CHAT_INPUT_HEIGHT)
        btn_color = config.COLOR_UI_ACCENT if self.chat_input_text else (60, 60, 60)
        pygame.draw.rect(self.screen, btn_color, btn_rect, border_radius=6)
        pygame.draw.rect(self.screen, (100, 100, 100), btn_rect, 1, border_radius=6)
        
        btn_text = self.small_font.render("发送", True, (30, 30, 30) if self.chat_input_text else (150, 150, 150))
        text_rect = btn_text.get_rect(center=btn_rect.center)
        self.screen.blit(btn_text, text_rect)
    
    def _draw_chat_stickers(self, x, y, width):
        """绘制表情贴纸栏（底部固定，自动换行）"""
        import pygame
        
        # 标签
        label = self.small_font.render("表情:", True, config.COLOR_UI_TEXT_SECONDARY)
        self.screen.blit(label, (x, y))
        
        # 表情按钮（自动换行，确保不溢出）
        btn_size = 36
        gap = 6
        start_x = x + 40
        start_y = y + 20
        max_per_row = (width - 40) // (btn_size + gap)
        
        for i, sticker in enumerate(config.CHAT_STICKERS):
            row = i // max_per_row
            col = i % max_per_row
            btn_x = start_x + col * (btn_size + gap)
            btn_y = start_y + row * (btn_size + gap)
            
            # 确保不超出底部边界
            if btn_y + btn_size > config.WINDOW_HEIGHT - config.PANEL_PADDING:
                break
            
            btn_rect = pygame.Rect(btn_x, btn_y, btn_size, btn_size)
            pygame.draw.rect(self.screen, (50, 50, 50), btn_rect, border_radius=6)
            pygame.draw.rect(self.screen, (80, 80, 80), btn_rect, 1, border_radius=6)
            
            # 渲染emoji（使用中等字体）
            emoji_text = self.small_font.render(sticker, True, (255, 255, 255))
            emoji_rect = emoji_text.get_rect(center=btn_rect.center)
            self.screen.blit(emoji_text, emoji_rect)
    
    def _truncate_text_to_width(self, text, max_width):
        """截断文本到指定宽度"""
        for i in range(len(text), 0, -1):
            test_surface = self.font.render(text[:i], True, (255, 255, 255))
            if test_surface.get_width() <= max_width:
                return text[:i]
        return ""
    
    def add_chat_message(self, sender, content, msg_type='text', is_self=False):
        """添加聊天消息"""
        import time
        self.chat_messages.append({
            'sender': sender,
            'content': content,
            'type': msg_type,
            'is_self': is_self,
            'timestamp': time.time()
        })
        # 限制消息数量
        if len(self.chat_messages) > config.CHAT_MAX_MESSAGES:
            self.chat_messages.pop(0)
        # 自动滚动到底部
        self.chat_scroll_offset = 0
    
    def scroll_chat_messages(self, amount):
        """滚动聊天消息
        
        Args:
            amount: 滚动方向和数值，正值向上滚动（查看历史消息），负值向下滚动
        """
        # 计算最大滚动范围
        line_height = 22
        chat_area_height = 200  # 估算值，实际由_draw_chat_messages计算
        max_visible = int(chat_area_height / line_height)
        total_messages = len(self.chat_messages)
        max_scroll = max(0, total_messages - max_visible)
        
        # 更新滚动偏移
        self.chat_scroll_offset -= amount  # 反转方向（event.y正值是向上滚动）
        self.chat_scroll_offset = max(0, min(max_scroll, self.chat_scroll_offset))
    
    def add_pocket_feedback(self, x, y, piece_type):
        """添加棋子入袋反馈效果"""
        import time
        self.pocket_feedbacks.append({
            'x': x,
            'y': y,
            'piece_type': piece_type,
            'start_time': time.time()
        })
    
    def update_and_draw_pocket_feedbacks(self):
        """更新并绘制棋子入袋反馈效果"""
        import time
        current_time = time.time()
        
        # 过滤过期效果
        active_feedbacks = []
        for feedback in self.pocket_feedbacks:
            elapsed = current_time - feedback['start_time']
            if elapsed < config.POCKET_FEEDBACK_DURATION:
                active_feedbacks.append(feedback)
                self._draw_pocket_feedback(feedback, elapsed)
        
        self.pocket_feedbacks = active_feedbacks
    
    def _draw_pocket_feedback(self, feedback, elapsed):
        """绘制单个入袋反馈效果 - 使用半透明表面实现真正的alpha混合"""
        import pygame
        progress = elapsed / config.POCKET_FEEDBACK_DURATION
        
        # 扩散的圆圈
        x, y = int(feedback['x']), int(feedback['y'])
        max_radius = config.POCKET_FEEDBACK_MAX_RADIUS
        current_radius = int(max_radius * progress)
        
        # 获取棋子颜色
        piece_type = feedback['piece_type']
        if piece_type == 'black':
            base_color = config.COLOR_BLACK_PIECE
        elif piece_type == 'white':
            base_color = config.COLOR_WHITE_PIECE
        else:
            base_color = config.COLOR_QUEEN
        
        # 计算透明度（随时间衰减）
        alpha = int(255 * (1 - progress))
        if alpha <= 0:
            return
        
        # 创建临时表面用于绘制半透明效果
        # 扩散圆环
        if current_radius > 0:
            ring_surface = pygame.Surface((current_radius * 2 + 10, current_radius * 2 + 10), pygame.SRCALPHA)
            ring_color = (*base_color, alpha)
            pygame.draw.circle(ring_surface, ring_color, 
                              (current_radius + 5, current_radius + 5), current_radius, 3)
            self.screen.blit(ring_surface, (x - current_radius - 5, y - current_radius - 5))
            
            # 内填充（更透明的填充）
            inner_alpha = int(alpha * 0.5)
            fill_surface = pygame.Surface((current_radius * 2 + 10, current_radius * 2 + 10), pygame.SRCALPHA)
            fill_color = (*tuple(min(255, c + 50) for c in base_color), inner_alpha)
            fill_radius = max(0, current_radius - 8)
            if fill_radius > 0:
                pygame.draw.circle(fill_surface, fill_color, 
                                  (current_radius + 5, current_radius + 5), fill_radius)
                self.screen.blit(fill_surface, (x - current_radius - 5, y - current_radius - 5))
        
        # 中心闪烁点（高亮核心）
        if progress < 0.3:
            flash_alpha = int(255 * (1 - progress / 0.3))
            flash_surface = pygame.Surface((20, 20), pygame.SRCALPHA)
            # 白色光晕
            pygame.draw.circle(flash_surface, (255, 255, 255, flash_alpha), (10, 10), 8)
            self.screen.blit(flash_surface, (x - 10, y - 10))
            # 中心棋子颜色点
            core_surface = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(core_surface, (*base_color, flash_alpha), (5, 5), 5)
            self.screen.blit(core_surface, (x - 5, y - 5))
    
    def add_out_of_bounds_feedback(self, x, y, piece_type):
        """添加棋子出界反馈效果"""
        import time
        self.out_of_bounds_feedbacks.append({
            'x': x,
            'y': y,
            'piece_type': piece_type,
            'start_time': time.time()
        })
    
    def update_and_draw_out_of_bounds_feedbacks(self):
        """更新并绘制出界反馈效果"""
        import time
        current_time = time.time()
        
        # 过滤过期效果
        active_feedbacks = []
        for feedback in self.out_of_bounds_feedbacks:
            elapsed = current_time - feedback['start_time']
            if elapsed < config.OUT_OF_BOUNDS_FEEDBACK_DURATION:
                active_feedbacks.append(feedback)
                self._draw_out_of_bounds_feedback(feedback, elapsed)
        
        self.out_of_bounds_feedbacks = active_feedbacks
    
    def _draw_out_of_bounds_feedback(self, feedback, elapsed):
        """绘制单个出界反馈效果 - 使用半透明表面"""
        import pygame
        progress = elapsed / config.OUT_OF_BOUNDS_FEEDBACK_DURATION
        
        # 出界位置
        x, y = int(feedback['x']), int(feedback['y'])
        max_radius = 50
        current_radius = int(max_radius * progress)
        
        # 获取棋子颜色
        piece_type = feedback['piece_type']
        if piece_type == 'black':
            base_color = config.COLOR_BLACK_PIECE
        elif piece_type == 'white':
            base_color = config.COLOR_WHITE_PIECE
        else:
            base_color = config.COLOR_QUEEN
        
        # 计算透明度
        alpha = int(200 * (1 - progress))
        if alpha <= 0:
            return
        
        # 绘制X形标记（出界标志）
        if current_radius > 0:
            # 创建临时表面
            size = current_radius * 2 + 10
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            center = size // 2
            
            # 绘制红色X
            x_color = (255, 50, 50, alpha)
            line_width = max(2, int(4 * (1 - progress)))
            
            # 两条对角线
            pygame.draw.line(surface, x_color, 
                           (center - current_radius//2, center - current_radius//2),
                           (center + current_radius//2, center + current_radius//2), line_width)
            pygame.draw.line(surface, x_color,
                           (center + current_radius//2, center - current_radius//2),
                           (center - current_radius//2, center + current_radius//2), line_width)
            
            # 外圈警示环
            ring_color = (255, 100, 100, alpha // 2)
            pygame.draw.circle(surface, ring_color, (center, center), current_radius, 2)
            
            self.screen.blit(surface, (x - center, y - center))
        
        # 中心闪烁点
        if progress < 0.2:
            flash_alpha = int(255 * (1 - progress / 0.2))
            flash_surface = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(flash_surface, (255, 0, 0, flash_alpha), (8, 8), 6)
            self.screen.blit(flash_surface, (x - 8, y - 8))
    
    def flip(self):
        """刷新显示"""
        pygame.display.flip()
