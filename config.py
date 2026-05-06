"""克朗球游戏配置常量"""

# 窗口设置
WINDOW_WIDTH = 1560
WINDOW_HEIGHT = 960
WINDOW_TITLE = "Carrom - 克朗球"
FPS = 60

# UI区域设置 - 三栏布局
LEFT_PANEL_WIDTH = 300  # 左侧UI面板宽度
RIGHT_PANEL_WIDTH = 300  # 右侧聊天面板宽度
CENTER_AREA_WIDTH = WINDOW_WIDTH - LEFT_PANEL_WIDTH - RIGHT_PANEL_WIDTH  # 中间游戏区域

# 棋盘设置 - 在中心区域居中
BOARD_SIZE = 900
BOARD_OFFSET_X = LEFT_PANEL_WIDTH + (CENTER_AREA_WIDTH - BOARD_SIZE) // 2
BOARD_OFFSET_Y = (WINDOW_HEIGHT - BOARD_SIZE) // 2

# 字体配置
FONT_PATH = None  # 使用系统默认字体，Windows可改为 "C:/Windows/Fonts/simhei.ttf" 等中文字体
FONT_SIZE = 28
FONT_SIZE_LARGE = 48

# 颜色定义
COLOR_BACKGROUND = (139, 90, 43)  # 木纹深棕色
COLOR_BOARD = (210, 180, 140)     # 浅木色
COLOR_BOARD_BORDER = (101, 67, 33)  # 深木色边框
COLOR_POCKET = (0, 0, 0)          # 口袋黑色
COLOR_CENTER_CIRCLE = (139, 90, 43)  # 中央圆圈
COLOR_BASE_LINE = (139, 90, 43)   # 基准线

# 棋子颜色
COLOR_BLACK_PIECE = (30, 30, 30)
COLOR_WHITE_PIECE = (245, 245, 245)
COLOR_QUEEN = (220, 20, 60)       # 红皇后
COLOR_STRIKER = (160, 160, 160)   # 击球器灰色
COLOR_AIM_LINE = (255, 255, 0, 180)  # 瞄准线黄色
COLOR_POWER_BAR = (0, 255, 0)     # 力度条

# UI颜色 - 优化配色避免冲突
COLOR_UI_TEXT = (255, 255, 255)
COLOR_UI_TEXT_SECONDARY = (180, 180, 180)
COLOR_UI_BG = (42, 42, 42)  # 面板背景深灰
COLOR_UI_ACCENT = (210, 180, 140)  # 木纹强调色
COLOR_BADGE_BLACK = (30, 30, 30)  # 黑棋子徽章背景
COLOR_BADGE_WHITE = (245, 245, 245)  # 白棋子徽章背景
COLOR_TEXT_ON_BLACK = (255, 255, 255)  # 黑底上的白字
COLOR_TEXT_ON_WHITE = (30, 30, 30)  # 白底上的黑字

# 聊天消息颜色
COLOR_CHAT_SELF_BG = (70, 130, 180)  # 自己消息背景（蓝色系）
COLOR_CHAT_OTHER_BG = (60, 60, 60)  # 他人消息背景
COLOR_CHAT_SYSTEM = (180, 180, 100)  # 系统消息
COLOR_CHAT_INPUT_BG = (50, 50, 50)  # 输入框背景

# 入袋反馈效果
POCKET_FEEDBACK_DURATION = 1.5  # 反馈显示时间（秒）
POCKET_FEEDBACK_MAX_RADIUS = 60  # 反馈扩散最大半径

# 出界设置
OUT_OF_BOUNDS_SPEED_THRESHOLD = 900  # 出界速度阈值（像素/秒）- 降低阈值以便更容易触发
OUT_OF_BOUNDS_FEEDBACK_DURATION = 1.0  # 出界反馈显示时间
OUT_OF_BOUNDS_CHECK_MARGIN = 50  # 出界检测边界余量（超出棋盘50px即算作出界）

# 聊天面板配置
CHAT_MAX_MESSAGES = 50  # 最大显示消息数

# 击球预设配置
SHOT_PRESETS_MAX = 10  # 最大预设数量
SHOT_PRESET_HEIGHT = 32  # 预设按钮高度

# 物理参数 - 基于窗口尺寸的比例
PIECE_RADIUS = 15
STRIKER_RADIUS = 22
POCKET_RADIUS = 35

# 中央圆圈和摆放区域
CENTER_CIRCLE_RADIUS = 120
CENTER_INNER_RADIUS = 45  # 最内圈摆放皇后

# 基准线位置 (距离边缘的距离)
BASE_LINE_OFFSET = 80
SIDE_BASE_LINE_OFFSET = 100  # 左右发球线距离左右边缘的距离

# Pymunk物理参数
PIECE_MASS = 1.0
STRIKER_MASS = 2.0
ELASTICITY = 0.92
FRICTION = 0.3
DAMPING = 0.50  # 增大阻尼，让球更快停下
STOP_VELOCITY_THRESHOLD = 25  # 低于此速度时急剧减速至停止
STOP_DAMPING = 0.85  # 低速时的强阻尼
MAX_POWER = 2500
POWER_CHARGE_RATE = 80  # 每秒蓄力速度

# 游戏设置
TOTAL_BLACK_PIECES = 9
TOTAL_WHITE_PIECES = 9
TOTAL_QUEENS = 1

# 游戏状态
STATE_WAITING_FOR_STRIKER = "waiting_striker"
STATE_POSITION_CONFIRMED = "position_confirmed"  # 位置已确认，等待选角度
STATE_ANGLE_CONFIRMED = "angle_confirmed"  # 角度已确认，等待蓄力击球
STATE_SHOOTING = "shooting"
STATE_RESOLVING = "resolving"
STATE_WAITING_FOCUS = "waiting_focus"  # 鼠标不在棋盘区域，等待聚焦

# 左侧面板布局常量（流式布局）
PANEL_PADDING = 20
TITLE_HEIGHT = 80
HINTS_HEIGHT = 100
INFO_HEIGHT = 120
STATE_HEIGHT = 80
POWER_AREA_HEIGHT = 120
LINE_GAP = 15
SECTION_GAP = 25

# 右侧面板（聊天）布局常量
CHAT_SWITCHER_HEIGHT = 55
CHAT_TITLE_HEIGHT = 45
CHAT_INPUT_HEIGHT = 38
CHAT_SEND_BTN_WIDTH = 50
CHAT_MESSAGE_PADDING = 8
CHAT_AVATAR_SIZE = 28
CHAT_MAX_MESSAGE_WIDTH = 220  # 扩宽后的消息最大宽度
