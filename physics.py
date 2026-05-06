"""Pymunk 物理引擎封装"""
import pymunk
import config


class PhysicsWorld:
    """管理 Pymunk 物理世界"""
    
    def __init__(self):
        self.space = pymunk.Space()
        self.space.damping = config.DAMPING
        self.space.iterations = 10  # 提高迭代次数以稳定碰撞
        
        # 存储碰撞回调
        self.pocket_callbacks = []
        
        self._create_boundaries()
        self._create_pockets()
    
    def _create_boundaries(self):
        """创建棋盘四壁作为边界"""
        left = config.BOARD_OFFSET_X
        right = left + config.BOARD_SIZE
        top = config.BOARD_OFFSET_Y
        bottom = top + config.BOARD_SIZE
        
        # 四边边界线
        static_body = self.space.static_body
        boundaries = [
            pymunk.Segment(static_body, (left, top), (right, top), 5),      # 上
            pymunk.Segment(static_body, (right, top), (right, bottom), 5),  # 右
            pymunk.Segment(static_body, (right, bottom), (left, bottom), 5), # 下
            pymunk.Segment(static_body, (left, bottom), (left, top), 5),      # 左
        ]
        
        for boundary in boundaries:
            boundary.elasticity = config.ELASTICITY
            boundary.friction = config.FRICTION
            self.space.add(boundary)
    
    def _create_pockets(self):
        """创建四个口袋（传感器，用于检测入袋）"""
        left = config.BOARD_OFFSET_X
        right = left + config.BOARD_SIZE
        top = config.BOARD_OFFSET_Y
        bottom = top + config.BOARD_SIZE
        offset = config.POCKET_RADIUS + 5
        
        self.pockets = []
        pocket_positions = [
            (left + offset, top + offset),          # 左上
            (right - offset, top + offset),         # 右上
            (left + offset, bottom - offset),       # 左下
            (right - offset, bottom - offset),      # 右下
        ]
        
        for pos in pocket_positions:
            body = pymunk.Body(body_type=pymunk.Body.STATIC)
            body.position = pos
            shape = pymunk.Circle(body, config.POCKET_RADIUS)
            shape.sensor = True  # 传感器，不产生物理碰撞
            shape.collision_type = 2  # 口袋碰撞类型
            self.space.add(body, shape)
            self.pockets.append((body, shape))
    
    def add_piece(self, piece):
        """添加棋子到物理世界"""
        body = piece.body
        shape = piece.shape
        
        # 设置碰撞类型
        shape.collision_type = 1
        shape.elasticity = config.ELASTICITY
        shape.friction = config.FRICTION
        
        self.space.add(body, shape)
    
    def remove_piece(self, piece):
        """从物理世界移除棋子"""
        self.space.remove(piece.body, piece.shape)
    
    def check_pockets(self, pieces, handler_func):
        """手动检测棋子是否入袋"""
        for piece in pieces:
            if piece.pocketed:
                continue
            pos = piece.body.position
            for pocket_body, _ in self.pockets:
                pocket_pos = pocket_body.position
                distance = ((pos.x - pocket_pos.x) ** 2 + (pos.y - pocket_pos.y) ** 2) ** 0.5
                if distance < config.POCKET_RADIUS:
                    handler_func(piece)
                    break
    
    def step(self, dt, pieces=None, out_of_bounds_handler=None):
        """推进物理模拟
        
        Args:
            dt: 时间步长
            pieces: 棋子列表，用于检测出界
            out_of_bounds_handler: 出界回调函数，接收 (piece, position, speed) 参数
        """
        self.space.step(dt)
        
        # 应用静摩擦效果：低速时急剧减速
        for body in self.space.bodies:
            if body.body_type == pymunk.Body.DYNAMIC:
                speed = body.velocity.length
                if speed > 0:
                    if speed < config.STOP_VELOCITY_THRESHOLD:
                        # 低速时应用强阻尼，模拟静摩擦
                        new_speed = speed * config.STOP_DAMPING
                        if new_speed < 1.0:
                            # 速度极低时直接归零
                            body.velocity = (0, 0)
                            body.angular_velocity = 0
                        else:
                            body.velocity = body.velocity * config.STOP_DAMPING
        
        # 检测高速出界棋子
        if pieces and out_of_bounds_handler:
            self._check_out_of_bounds(pieces, out_of_bounds_handler)
    
    def _check_out_of_bounds(self, pieces, handler_func):
        """检测超出棋盘边界的高速棋子"""
        left = config.BOARD_OFFSET_X - config.OUT_OF_BOUNDS_CHECK_MARGIN
        right = config.BOARD_OFFSET_X + config.BOARD_SIZE + config.OUT_OF_BOUNDS_CHECK_MARGIN
        top = config.BOARD_OFFSET_Y - config.OUT_OF_BOUNDS_CHECK_MARGIN
        bottom = config.BOARD_OFFSET_Y + config.BOARD_SIZE + config.OUT_OF_BOUNDS_CHECK_MARGIN
        
        for piece in pieces:
            if piece.pocketed:
                continue
            
            pos = piece.body.position
            speed = piece.body.velocity.length
            
            # 只检测高速棋子（超过出界速度阈值）
            if speed < config.OUT_OF_BOUNDS_SPEED_THRESHOLD:
                continue
            
            # 检测是否超出棋盘边界 + 余量
            if pos.x < left or pos.x > right or pos.y < top or pos.y > bottom:
                handler_func(piece, pos, speed)
    
    def all_bodies_stopped(self, velocity_threshold=5):
        """检查所有动态物体是否已停止运动"""
        for body in self.space.bodies:
            if body.body_type == pymunk.Body.DYNAMIC:
                if body.velocity.length > velocity_threshold:
                    return False
        return True
