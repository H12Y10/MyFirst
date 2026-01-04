from collections import deque
import random


class MazeSolver:
    """
    八方向迷宫求解器类

    使用倾斜优先的广度优先搜索(BFS)算法，在支持八方向移动（包括对角线）的迷宫中
    寻找从起点到终点的最短路径。包含迷宫生成、文件操作和路径可视化功能。

    Attributes:
        size (int): 迷宫的尺寸（size x size的方格）
        maze (list): 二维列表表示的迷宫数据结构，0表示通路，1表示墙壁
        start (tuple): 起点坐标，固定为(0, 0)
        end (tuple): 终点坐标，固定为(size-1, size-1)
        path (list): 存储找到的最短路径坐标序列
        directions (list): 移动方向列表，按倾斜优先顺序排列
    """

    def __init__(self, size=10):
        """
        初始化迷宫求解器实例

        Args:
            size (int, optional): 迷宫的尺寸（将生成size×size的迷宫），默认为10
        """
        self.size = size
        self.maze = None  # 迷宫二维数组，初始化为None
        self.start = (0, 0)  # 起点坐标(左上角)
        self.end = (size - 1, size - 1)  # 终点坐标(右下角)
        self.path = []  # 存储找到的路径坐标列表
        # 倾斜方向优先的移动方向定义：对角线方向在前，直线方向在后
        self.directions = [
            (-1, -1),  # 左上移动
            (-1, 1),  # 右上移动
            (1, -1),  # 左下移动
            (1, 1),  # 右下移动
            (-1, 0),  # 向上移动
            (1, 0),  # 向下移动
            (0, -1),  # 向左移动
            (0, 1)  # 向右移动
        ]

    def get_valid_wall_probability(self):
        """
        交互式获取有效的墙壁概率值（带完整输入验证）

        该方法会持续提示用户输入，直到获得合法的概率值(0-1之间)。
        支持空输入(使用默认值)和错误输入的友好提示。
        """
        while True:
            try:
                user_input = input("请输入墙壁概率 (0-1): ").strip()

                # 处理空输入情况：用户直接按回车键
                if user_input == "":
                    print("使用默认值0.2")
                    return 0.2  # 返回默认概率值

                wall_prob = float(user_input)  # 尝试将输入转换为浮点数

                # 验证概率值是否在合法范围内[0, 1]
                if 0 <= wall_prob <= 1:
                    return wall_prob  # 返回有效的概率值
                else:
                    # 范围错误提示
                    print("错误：墙壁概率必须在0到1之间，请重新输入。")

            except ValueError:
                # 类型转换错误处理（输入的不是数字）
                print("错误：请输入一个有效的数字。")

    def generate_maze_with_solution(self, wall_prob=0.2):
        """
        生成一个保证有通路的随机迷宫

        算法首先创建一条从起点到终点的基础路径确保连通性，
        然后根据墙壁概率随机生成其他通路和墙壁。

        Args:
            wall_prob (float, optional): 墙壁出现的概率，影响迷宫复杂度，默认为0.2

        Returns:
            list: 二维列表表示的迷宫，其中：
                 0 表示通路（可通行）
                 1 表示墙壁（不可通行）

        Note:
            - 起点(0,0)和终点(size-1,size-1)始终保证为通路
            - 迷宫保证至少存在一条从起点到终点的路径
        """
        # 初始化迷宫：全部填充为墙壁(1)
        maze = [[1 for _ in range(self.size)] for _ in range(self.size)]

        # 确保起点和终点是通路(0)
        maze[0][0] = 0
        maze[self.size - 1][self.size - 1] = 0

        # 创建一条基础路径确保连通性：从起点到终点
        x, y = 0, 0  # 从起点开始
        while x < self.size - 1 or y < self.size - 1:
            # 随机选择向右或向下移动，确保路径连通至终点
            if random.random() > 0.5 and x < self.size - 1:
                x += 1  # 向右移动
            elif y < self.size - 1:
                y += 1  # 向下移动
            maze[x][y] = 0  # 将路径位置设为通路

        # 随机生成其他通路：根据墙壁概率决定是否将墙壁改为通路
        for i in range(self.size):
            for j in range(self.size):
                # 只有当前位置是墙壁且随机数大于墙壁概率时，才改为通路
                if maze[i][j] == 1 and random.random() > wall_prob:
                    maze[i][j] = 0

        return maze

    def load_maze_from_file(self, filename):
        """
        从文本文件加载迷宫数据

        文件格式要求：每行包含空格分隔的0和1，表示迷宫的一行。
        文件必须是size×size的大小，与求解器初始化尺寸一致。

        Args:
            filename (str): 要加载的迷宫文件路径

        Returns:
            list or None: 成功加载返回迷宫二维数组，失败返回None

        Raises:
            FileNotFoundError: 当指定文件不存在时
            ValueError: 当文件格式不正确或尺寸不匹配时
        """
        try:
            # 文件名预处理：去除多余空格和引号，统一路径分隔符
            filename = filename.strip().replace('/', '\\').strip('"').strip("'")

            with open(filename, 'r', encoding='utf-8') as f:
                maze = []
                # 逐行读取文件内容
                for line in f:
                    # 将每行的数字字符串转换为整数列表
                    row = [int(x) for x in line.strip().split()]
                    if row:  # 忽略空行
                        maze.append(row)

                # 验证迷宫尺寸是否与求解器设置一致
                if len(maze) != self.size or any(len(row) != self.size for row in maze):
                    print(f"错误：迷宫必须是{self.size}×{self.size}的大小")
                    return None

                return maze  # 返回成功加载的迷宫

        except FileNotFoundError:
            print(f"错误：文件 '{filename}' 未找到")
            return None
        except Exception as e:
            print(f"读取文件时发生错误: {e}")
            return None

    def save_maze_to_file(self, filename, maze):
        """
        将当前迷宫保存到文本文件

        文件格式：每行包含空格分隔的0和1，便于其他程序读取。

        Args:
            filename (str): 要保存的目标文件名
            maze (list): 要保存的迷宫二维数组

        Returns:
            bool: 成功保存返回True，失败返回False（同时输出错误信息）
        """
        try:
            # 文件名预处理
            filename = filename.strip().replace('/', '\\').strip('"').strip("'")

            with open(filename, 'w', encoding='utf-8') as f:
                # 将迷宫数据逐行写入文件
                for row in maze:
                    # 将每行数字列表转换为空格分隔的字符串
                    f.write(' '.join(str(x) for x in row) + '\n')
            print(f"迷宫已成功保存到：{filename}")
            return True

        except Exception as e:
            print(f"保存文件时发生错误: 类型={type(e).__name__}, 信息={str(e)}")
            return False

    def is_valid(self, x, y):
        """
        检查指定坐标是否在迷宫内且可通行

        验证坐标是否在迷宫边界内，并且该位置不是墙壁。

        Args:
            x (int): 要检查的行坐标（垂直方向）
            y (int): 要检查的列坐标（水平方向）

        Returns:
            bool: 如果坐标有效且可通行返回True，否则返回False
        """
        # 检查坐标是否在迷宫范围内，并且该位置是通路(0)
        return 0 <= x < self.size and 0 <= y < self.size and self.maze[x][y] == 0

    def bfs_find_shortest_path(self):
        """
        使用倾斜优先的BFS算法寻找从起点到终点的最短路径

        采用广度优先搜索策略，保证找到的路径是最短的。
        搜索时优先考虑对角线方向（倾斜移动），这可能在某些迷宫布局中提高搜索效率。

        Returns:
            list or None: 找到的路径坐标列表（从起点到终点），未找到路径返回None

        Algorithm:
            1. 使用队列进行广度优先搜索
            2. 使用visited矩阵记录已访问位置避免重复
            3. 使用parent矩阵记录路径关系以便重构路径
            4. 倾斜方向优先：先尝试对角线移动

        Time Complexity: O(n²) 其中n为迷宫尺寸
        Space Complexity: O(n²) 用于存储访问矩阵和父节点矩阵
        """
        if not self.maze:
            print("错误：迷宫未初始化")
            return None

        # 初始化访问标记矩阵：记录哪些位置已经被访问过
        visited = [[False] * self.size for _ in range(self.size)]
        # 父节点矩阵：记录每个位置是从哪个位置访问过来的，用于重构路径
        parent = [[None] * self.size for _ in range(self.size)]
        # 使用双端队列作为BFS的数据结构
        queue = deque([self.start])
        # 标记起点为已访问
        visited[self.start[0]][self.start[1]] = True

        # BFS主循环：当队列不为空时继续搜索
        while queue:
            # 从队列左侧取出当前要处理的位置
            x, y = queue.popleft()

            # 终止条件：如果到达终点，重构并返回路径
            if (x, y) == self.end:
                path = []
                current_x, current_y = x, y

                # 从终点反向追踪到起点
                while (current_x, current_y) != self.start:
                    path.append((current_x, current_y))
                    current_x, current_y = parent[current_x][current_y]
                path.append(self.start)  # 添加起点

                return path[::-1]  # 反转路径，使其从起点到终点

            # 倾斜优先遍历：按照预定义的方向顺序尝试移动
            for dx, dy in self.directions:
                # 计算新位置的坐标
                nx, ny = x + dx, y + dy

                # 检查新位置是否有效且未被访问
                if self.is_valid(nx, ny) and not visited[nx][ny]:
                    visited[nx][ny] = True  # 标记为新访问
                    parent[nx][ny] = (x, y)  # 记录路径关系
                    queue.append((nx, ny))  # 将新位置加入队列

        return None  # 队列耗尽仍未找到路径，返回None

    def display_maze_with_path(self, path=None):
        """
        在控制台可视化显示迷宫和找到的路径

        使用字符图形方式显示迷宫，并用特殊符号标记起点、终点和路径。

        """
        if not self.maze:
            print("迷宫未初始化！")
            return

        # 创建迷宫的显示副本，避免修改原始数据
        display = [row[:] for row in self.maze]

        if path:
            # 在显示副本上标记路径
            for x, y in path:
                if (x, y) == self.start:
                    display[x][y] = 'S'  # 起点标记为'S'
                elif (x, y) == self.end:
                    display[x][y] = 'E'  # 终点标记为'E'
                else:
                    display[x][y] = '*'  # 路径标记为'*'

        # 输出迷宫地图和图例
        print("\n迷宫地图 (S:起点, E:终点, *:路径, 1:墙壁, 0:通路):")
        for row in display:
            # 将每行单元格转换为字符串并用空格分隔
            print(' '.join(str(cell) for cell in row))

        # 如果存在路径，输出路径详细信息
        if path:
            print(f"\n路径长度: {len(path)} 步")
            print(f"路径坐标: {path}")

    def display_maze_only(self):
        """
        简洁显示迷宫（不显示路径）

        以简单的网格格式显示当前迷宫状态，仅标记起点和终点。
        适用于快速查看迷宫布局。
        """
        if not self.maze:
            print("迷宫未初始化！")
            return

        print("\n当前迷宫:")
        # 遍历迷宫的每个单元格
        for i in range(self.size):
            for j in range(self.size):
                if (i, j) == self.start:
                    print("S", end=' ')  # 起点标记
                elif (i, j) == self.end:
                    print("E", end=' ')  # 终点标记
                else:
                    print(self.maze[i][j], end=' ')  # 普通单元格
            print()  # 换行到下一行

    def run(self):
        """
        迷宫求解器的主交互循环

        提供命令行菜单界面，支持迷宫生成、加载、求解、保存等完整功能。
        该方法构成程序的主要用户交互流程。
        """
        print("===== 八方向迷宫求解系统（倾斜遍历优先） =====")
        print("说明：算法优先考虑对角线方向移动，使用BFS保证最短路径")

        # 主循环：持续显示菜单直到用户选择退出1
        while True:
            print("\n" + "=" * 40)
            print("1. 自动生成迷宫")
            print("2. 从文件加载迷宫")
            print("3. 显示当前迷宫")
            print("4. 寻找最短路径（倾斜优先BFS）")
            print("5. 保存迷宫到文件")
            print("6. 退出系统")
            print("=" * 40)

            # 获取用户选择
            choice = input("请输入选择 (1-6): ").strip()

            if choice == '1':
                # 选项1：生成新迷宫
                wall_prob = self.get_valid_wall_probability()
                self.maze = self.generate_maze_with_solution(wall_prob)
                print("迷宫已生成！")
                self.display_maze_only()

            elif choice == '2':
                # 选项2：从文件加载迷宫
                filename = input("请输入迷宫文件名: ").strip()
                loaded_maze = self.load_maze_from_file(filename)
                if loaded_maze:
                    self.maze = loaded_maze
                    print("迷宫已加载！")
                    self.display_maze_only()
                else:
                    print("迷宫加载失败！")

            elif choice == '3':
                # 选项3：显示当前迷宫状态
                if self.maze:
                    self.display_maze_only()
                else:
                    print("请先生成或加载迷宫！")

            elif choice == '4':
                # 选项4：寻找并显示最短路径
                if self.maze:
                    print("正在使用倾斜优先BFS算法寻找最短路径...")
                    self.path = self.bfs_find_shortest_path()
                    if self.path:
                        print("找到路径！")
                        self.display_maze_with_path(self.path)
                    else:
                        print("未找到路径（NO PATH）")
                        self.display_maze_only()
                else:
                    print("请先生成或加载迷宫！")

            elif choice == '5':
                # 选项5：保存迷宫到文件
                if self.maze:
                    filename = input("请输入要保存的文件名: ").strip()
                    self.save_maze_to_file(filename, self.maze)
                else:
                    print("没有迷宫可保存！")

            elif choice == '6':
                # 选项6：退出程序
                print("感谢使用迷宫求解系统，再见！")
                break  # 退出主循环

            else:
                # 处理无效输入
                print("输入错误，请重新选择！")


if __name__ == "__main__":
    """
    程序主入口点
    """
    # 创建迷宫求解器实例（默认尺寸10×10）
    solver = MazeSolver(size=10)
    # 启动主交互循环
    solver.run()