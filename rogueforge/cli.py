#作用：命令行入口层。
"""version：打印版本

gen --seed 123：生成地图并打印

设计思路：

用 typer.Typer() 创建 app

每个子命令是一个函数

gen 函数流程：

用 seed 创建 RNG
调 generate_map
把 map.tiles 按行拼成字符串打印
CLI 不负责画地图算法，只负责把生成结果展示出来"""


from __future__ import annotations
import typer 
"""这个typer库主要用于命令行输入剩去自己重复写输入和检测的步骤
    使用@app。command
        def xxx（）: 再命令行输入对应的函数名，typer灰自动完成输入和检测的活，只需专注函数内容
        
"""
import random
import os
import msvcrt
import time

app = typer.Typer(help="RogueForge - 燃烧终端 Roguelike 引擎")



@app.command()
def version() -> None:
    typer.echo("RogueForge 0.1.0")


#判断新房间与已有房间是否重叠Ture代表重叠，Flase代表不重叠
def overlaps(new_room, rooms):
    if  not rooms:
        return False
    #我爱拆包
    x,y,w,h =new_room
    for ox,oy,ow,oh in rooms:
            left = x+w+1 <= ox
            right = ox + ow + 2 <= x
            above = y + h + 2 <= oy
            below = oy + oh + 2 <= y
            if not(left or right or above or below):
                return True

    return False

#随机生成房间
def generate_rooms(r, witdh, hieght):
    rooms = []
    #需要几个房间
    target = r.randint(4, 6)

    for _ in range(200):
        if len(rooms) == target:
                break
        # 定房间宽高，
        w = r.randint(10, 15)
        h = r.randint(10, 15)
        # 算左上角，保证整个房间塞进地图，还留边界墙
        x = r.randint(1, witdh - w - 1)
        y = r.randint(1, hieght - h - 1)
        #组装房间
        cadnidate = (x,y,w,h)
        #判断是否重叠
        
        if not overlaps(cadnidate,rooms):
            rooms.append(cadnidate)
        #达到数量退出

    #给房间按x排序
    rooms.sort(key=lambda room: room[0])
    
    return rooms
            

#制造房间函数
def carve_room(tiles, room):
    x,y,w,h = room
    # ② 挖一个房间：y 从 2 到 5，x 从 3 到 15，改成 "."
    # 双层 for 循环
    for yy in range(y, y+h):
        for xx in range(x, x+w):
            tiles[yy][xx] = "."


#room_center算房间中心点
def room_center(room):
    #放置出生点和
    x,y,w,h = room
    return x+w//2,y+h//2
    
    



#连接每一个房间
def connect_rooms(tiles, room_a, room_b):
    x1, y1 = room_center(room_a)
    x2, y2 = room_center(room_b)

    # 横着挖
    for xx in range(min(x1, x2), max(x1, x2) + 1):
        if tiles[y1][xx] == "#":
            tiles[y1][xx] = "."

    # 竖着挖
    for yy in range(min(y1, y2), max(y1, y2) + 1):
        if tiles[yy][x2] == "#":
            tiles[yy][x2] = "."


def buid_map(r,witdh,hieght):
    rooms =generate_rooms(r,witdh,hieght)
    #boss列表
    monsters = []

    # 2. 建全墙地图
    tiles = [["#" for _ in range(witdh)] for _ in range(hieght)]
    # 3. 挖出所有房间
    for room in rooms:
        carve_room(tiles, room)


    # 4. 连接相邻房间
    for i in range(1, len(rooms)):
        connect_rooms(tiles, rooms[i - 1], rooms[i])

    # 5. 出生点 = 第一个房间中心，楼梯 = 最后一个房间中心
    start = room_center(rooms[0])
    stairs = room_center(rooms[-1])
    #在算出start和stairs后再计算boss的位置
    for idx ,(rx, ry, rw, rh) in enumerate(rooms[1:], start=1):
        while True:
            gx = r.randint(rx, rx + rw - 1)
            gy = r.randint(ry, ry + rh - 1)
            if (gx, gy) != stairs and (gx, gy) != start:
                break
        monsters.append({"x": gx, "y": gy, "hp": 20, "atk": 3,"rooms": idx,"active": False})

    #地形里放楼梯，不写 @
    sx, sy = stairs
    tiles[sy][sx] = ">"

    return tiles, start, stairs ,monsters
#组装函数
@app.command()
def gen(seed: int | None = None) -> None:
    """生成一张最小固定地图（第1小步）。"""
    witdh  = 60
    hieght =24
    if seed  is None :
        seed = random.randint(100,1000)
        typer.echo(f"本次种子：{seed}")
    r =random.Random(seed)

    tiles,start,stairs,monsters = buid_map(r,witdh,hieght)

    # 打印时才把 @ 叠上去，不改 tiles
    px, py = start
    for y in range(hieght):
        row = []
        for x in range(witdh):
            if x == px and y == py:
                row.append("@")
            else:
                row.append(tiles[y][x])
        typer.echo("".join(row))

    '''#调用generate_rooms函数创建创建房间
    rooms = generate_rooms(r,witdh,hieght)


    #建立二位列表，height行、width个“#”
    tiles = [["#" for i in range(witdh)] for i in range(hieght)]
    
    #循环创建房间
    for room in rooms:
        carve_room(tiles,room)
    for i in range(1, len(rooms)):
        connect_rooms(tiles, rooms[i - 1], rooms[i])
    #算第一个房间的出生点
    cx, cy = room_center(rooms[0])
    tiles[cy][cx] = "@"

    #算传送阵
    ex, ey = room_center(rooms[-1])
    tiles[ey][ex] = ">"



    # ④ 按行打印
    for row in tiles:
        typer.echo("".join(row))
'''


def draw(tiles, px, py, width, height, floor, seed,mosters,hp,max_hp):
    os.system("cls")
    typer.echo(f"第 {floor} 层 | 种子={seed} | 血量{hp}/{max_hp}")
    monster_pos = {(m["x"], m["y"]) for m in mosters}
    
    for y in range(height):
        row = []
        for x in range(width):
            if x == px and y == py:
                row.append("@")
            elif (x, y) in monster_pos:
                row.append("g")
            else:
                row.append(tiles[y][x])
        typer.echo("".join(row))
    typer.echo("w、s、a、d移动")
        

#攻击boss函数
def attack_monster(monsters, nx, ny, player_atk):
    for m in monsters:
        if m["x"] == nx and m["y"] == ny:
            m["hp"] -= player_atk
            if m["hp"] <= 0:
                 monsters.remove(m)
            return True
    return False




@app.command()
def play(seed: int | None = None) -> None:
    witdh = 70
    hieght = 30
    floor = 1

    if seed is None:
        seed = random.randint(100, 1000)
        typer.echo(f"本次种子：{seed}")

    r = random.Random(seed)
    tiles, start, stairs, monsters= buid_map(r, witdh, hieght)
    px, py = start

    moves = {
        "w": (0, -1),
        "s": (0, 1),
        "a": (-1, 0),
        "d": (1, 0),
    }
    player_hp =30
    player_max_hp = 30
    player_atk = 10
        # 先画一次初始画面
    draw(tiles, px, py, witdh, hieght, floor, seed,monsters,player_max_hp,player_hp)

    while True:
       
        # 阻塞等一个按键，不回车，也不会空转刷新
        key = msvcrt.getch()

        # 方向键/功能键会返回 b'\xe0' 或 b'\x00' 再加一个字节，先跳过
        if key in (b"\xe0", b"\x00"):
            msvcrt.getch()
            continue

        try:
            cmd = key.decode("utf-8").lower()
        except UnicodeDecodeError:
            continue

        if cmd == "q":
            break

        if cmd not in moves:
            continue

        dx, dy = moves[cmd]
        nx, ny = px + dx, py + dy

        # 撞墙或越界：直接继续，不重画
        if not (0 <= nx < witdh and 0 <= ny < hieght and tiles[ny][nx] != "#"):
            continue

        #判断有没有发生战斗
        if attack_monster(monsters, nx, ny, player_atk):
            draw(tiles, px, py, witdh, hieght, floor, seed, monsters, player_max_hp, player_hp)
            continue
        px, py = nx, ny

        if (px, py) == stairs:
            floor += 1
            tiles, start, stairs,monsters= buid_map(r, witdh, hieght)
            px, py = start

        # 只有成功移动/换层后才重画
        draw(tiles, px, py, witdh, hieght, floor, seed,monsters,player_hp,player_max_hp)
        

        

     
