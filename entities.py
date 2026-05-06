"""游戏实体类：棋子、击球器、口袋"""
import pymunk
import config
import math


class Piece:
    """棋子类（黑、白、皇后）"""
    
    TYPE_BLACK = "black"
    TYPE_WHITE = "white"
    TYPE_QUEEN = "queen"
    
    def __init__(self, x, y, piece_type):
        self.type = piece_type
        self.pocketed = False
        
        # 创建物理体
        self.body = pymunk.Body(config.PIECE_MASS, pymunk.moment_for_circle(
            config.PIECE_MASS, 0, config.PIECE_RADIUS
        ))
        self.body.position = (x, y)
        
        # 创建碰撞形状
        self.shape = pymunk.Circle(self.body, config.PIECE_RADIUS)
        self.shape.game_piece = self  # 反向引用以便碰撞检测
    
    def get_color(self):
        """获取棋子显示颜色"""
        if self.type == self.TYPE_BLACK:
            return config.COLOR_BLACK_PIECE
        elif self.type == self.TYPE_WHITE:
            return config.COLOR_WHITE_PIECE
        else:
            return config.COLOR_QUEEN
    
    def get_display_radius(self):
        """获取显示半径"""
        return config.PIECE_RADIUS


class Striker:
    """击球器类"""
    
    def __init__(self, x=None, y=None):
        self.radius = config.STRIKER_RADIUS
        
        # 创建物理体
        self.body = pymunk.Body(config.STRIKER_MASS, pymunk.moment_for_circle(
            config.STRIKER_MASS, 0, self.radius
        ))
        
        if x is not None and y is not None:
            self.body.position = (x, y)
        else:
            # 默认放在底部中央
            self.reset_position()
        
        # 创建碰撞形状
        self.shape = pymunk.Circle(self.body, self.radius)
        self.shape.elasticity = config.ELASTICITY
        self.shape.friction = config.FRICTION
    
    def reset_position(self, x=None):
        """重置位置到底线"""
        if x is None:
            # 棋盘中央
            x = config.BOARD_OFFSET_X + config.BOARD_SIZE // 2
        
        # 根据当前玩家决定放在哪一侧
        # 这里由外部设置
        self.body.position = (x, self.get_base_y())
        self.body.velocity = (0, 0)
        self.body.angular_velocity = 0
    
    def get_base_y(self, is_black_turn=True):
        """获取当前玩家的基准线Y坐标"""
        if is_black_turn:
            # 黑方在底部
            return config.BOARD_OFFSET_Y + config.BOARD_SIZE - config.BASE_LINE_OFFSET
        else:
            # 白方在顶部
            return config.BOARD_OFFSET_Y + config.BASE_LINE_OFFSET
    
    def set_position_on_base_line(self, x, is_black_turn=True):
        """在基准线上设置位置（限制在本方左右基准线范围内）"""
        y = self.get_base_y(is_black_turn)
        
        # 限制在本方左右基准线范围内（与垂直线对齐）
        min_x = config.BOARD_OFFSET_X + config.BASE_LINE_OFFSET + self.radius
        max_x = config.BOARD_OFFSET_X + config.BOARD_SIZE - config.BASE_LINE_OFFSET - self.radius
        x = max(min_x, min(max_x, x))
        
        self.body.position = (x, y)
        self.body.velocity = (0, 0)
        self.body.angular_velocity = 0
    
    def shoot(self, angle, power):
        """击球"""
        dx = math.cos(angle) * power
        dy = math.sin(angle) * power
        self.body.velocity = (dx, dy)
    
    def get_position(self):
        """获取当前位置"""
        return self.body.position
    
    def is_stopped(self, threshold=5):
        """检查是否已停止"""
        return self.body.velocity.length < threshold


class Pocket:
    """口袋类（仅用于渲染）"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = config.POCKET_RADIUS
    
    def contains(self, x, y):
        """检查点是否在口袋范围内"""
        dx = x - self.x
        dy = y - self.y
        return (dx * dx + dy * dy) <= self.radius * self.radius


def create_initial_pieces():
    """创建初始摆放的19个棋子 - 以棋盘为参考系"""
    pieces = []
    # 棋盘中心点（物理坐标）
    center_x = config.BOARD_OFFSET_X + config.BOARD_SIZE // 2
    center_y = config.BOARD_OFFSET_Y + config.BOARD_SIZE // 2
    
    # 皇后放正中央
    pieces.append(Piece(center_x, center_y, Piece.TYPE_QUEEN))
    
    # 六边形排列的6个内圈
    inner_radius = config.PIECE_RADIUS * 2.2
    for i in range(6):
        angle = math.pi / 3 * i  # 60度间隔
        x = center_x + math.cos(angle) * inner_radius
        y = center_y + math.sin(angle) * inner_radius
        # 交替黑白
        ptype = Piece.TYPE_BLACK if i % 2 == 0 else Piece.TYPE_WHITE
        pieces.append(Piece(x, y, ptype))
    
    # 外圈12个
    outer_radius = config.PIECE_RADIUS * 4.4
    for i in range(12):
        angle = math.pi / 6 * i + math.pi / 12  # 30度间隔，偏移
        x = center_x + math.cos(angle) * outer_radius
        y = center_y + math.sin(angle) * outer_radius
        # 按规则：每两个同色，但错开
        ptype = Piece.TYPE_BLACK if (i // 2) % 2 == 0 else Piece.TYPE_WHITE
        pieces.append(Piece(x, y, ptype))
    
    return pieces


def create_pockets():
    """创建四个口袋"""
    left = config.BOARD_OFFSET_X
    right = left + config.BOARD_SIZE
    top = config.BOARD_OFFSET_Y
    bottom = top + config.BOARD_SIZE
    offset = config.POCKET_RADIUS + 5
    
    return [
        Pocket(left + offset, top + offset),      # 左上
        Pocket(right - offset, top + offset),       # 右上
        Pocket(left + offset, bottom - offset),     # 左下
        Pocket(right - offset, bottom - offset),    # 右下
    ]
