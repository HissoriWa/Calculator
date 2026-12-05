import numpy as np
from collections import deque

#region XSet

(Neutral, Midair, Acc, Walk, Run) = range(0, 5)
(Stand, FrontDuck, BackDuck) = range(51, 54)
(Normal, Star, Ice, Water, Wind, LowG) = range(100, 700, 100)

# C# の double[][] (Acc, MAcc, BAcc 等) に対応するため float64 のまま保持
AccsX = {
    Normal: {
        Neutral: [0.00, 0.00, 0.00, 0.00],
        Midair: [0.08, 0.03, 0.03, 0.03],
        Acc: [0.08, 0.06, 0.029, 0.021],
        Walk: [0.10, 0.03, 0.03, 0.03],
        Run: [0.10, 0.06, 0.029, 0.035],
        Stand: [0.05, 0.05, 0.035, 0.035],
        FrontDuck: [0.06, 0.06, 0.05, 0.05],
        BackDuck: [0.07, 0.07, 0.06, 0.06],
    },
    Star: {
        Neutral: [0.00, 0.00, 0.00, 0.00],
        Midair: [0.11, 0.04, 0.04, 0.04],
        Acc: [0.11, 0.078, 0.039, 0.039],
        Walk: [0.13, 0.04, 0.04, 0.04],
        Run: [0.13, 0.078, 0.039, 0.039],
        Stand: [0.05, 0.05, 0.035, 0.035],
        FrontDuck: [0.06, 0.06, 0.05, 0.05],
        BackDuck: [0.07, 0.07, 0.06, 0.06],
    },
    Ice: {
        Neutral: [0.00, 0.00, 0.00, 0.00],
        Midair: [0.08, 0.03, 0.03, 0.03],
        Acc: [0.08, 0.06, 0.029, 0.021],
        Walk: [0.02, 0.04, 0.04, 0.04],
        Run: [0.02, 0.06, 0.028, 0.013],
        Stand: [0.015, 0.015, 0.013, 0.013],
        FrontDuck: [0.018, 0.018, 0.015, 0.015],
        BackDuck: [0.018, 0.018, 0.018, 0.018],
    },
    Water: {
        Neutral: [0.025, 0.025, 0.025, 0.025],
        Midair: [0.025, 0.025, 0.025, 0.025],
        Acc: [0.025, 0.025, 0.025, 0.025],
        Walk: [0.025, 0.025, 0.025, 0.025],
        Run: [0.025, 0.025, 0.025, 0.025],
        Stand: [0.04, 0.04, 0.04, 0.04],
        FrontDuck: [0.04, 0.04, 0.04, 0.04],
        BackDuck: [0.04, 0.04, 0.04, 0.04],
    },
    LowG: {
        Neutral: [0.00, 0.00, 0.00, 0.00],
        Midair: [0.08, 0.03, 0.03, 0.03],
        Acc: [0.08, 0.06, 0.029, 0.021],
        Walk: [0.10, 0.03, 0.03, 0.03],
        Run: [0.10, 0.06, 0.029, 0.035],
        Stand: [0.05, 0.05, 0.035, 0.035],
        FrontDuck: [0.06, 0.06, 0.05, 0.05],
        BackDuck: [0.07, 0.07, 0.06, 0.06],
    },
    Wind: {
        Neutral: [0.00, 0.00, 0.00, 0.00],
        Midair: [0.08, 0.03, 0.03, 0.03],
        Acc: [0.08, 0.06, 0.029, 0.021],
        Walk: [0.10, 0.03, 0.03, 0.03],
        Run: [0.10, 0.06, 0.029, 0.035],
        Stand: [0.05, 0.05, 0.035, 0.035],
        FrontDuck: [0.06, 0.06, 0.05, 0.05],
        BackDuck: [0.07, 0.07, 0.06, 0.06],
    },
}


def tof(value):
    return np.float32(value)


Borders_x = {
    Normal: [tof(0.5), tof(1.5), tof(2.25), tof(3.0)],
    Star: [tof(0.5), tof(2.0), tof(4.0), tof(4.0)],
    Ice: [tof(0.5), tof(1.5), tof(2.25), tof(3.0)],
    Water: [tof(0.0), tof(0.0), tof(0.0), tof(0.0)],
    LowG: [tof(0.5), tof(1.5), tof(2.25), tof(3.0)],
    Wind: [tof(0.5), tof(1.5), tof(2.25), tof(3.0)],
}

max_speed_x = {
    Normal: {0: tof(3.0), 1: tof(1.5)},
    Star: {0: tof(4.0), 1: tof(2.0)},
    Ice: {0: tof(3.0), 1: tof(1.5)},
    Water: {0: tof(0.5625), 1: tof(1.125)},
    LowG: {0: tof(1.5), 1: tof(1.5)},
    Wind: {0: tof(3.0), 1: tof(1.5)},
}

# C# の (isGround ? 0.1f : 0.09f) に対応するため float32 (binary32) で保持・演算する
Reverse_Acc = {
    Normal: {0: [tof(0.09), tof(0.09), tof(0.09), tof(0.09)], 1: [tof(0.1), tof(0.1), tof(0.1), tof(0.1)]},
    Star: {0: [tof(0.12), tof(0.12), tof(0.12), tof(0.12)], 1: [tof(0.1), tof(0.1), tof(0.1), tof(0.1)]},
    Ice: {0: [tof(0.09), tof(0.09), tof(0.09), tof(0.09)], 1: [tof(0.02), tof(0.02), tof(0.02), tof(0.02)]},
    Water: {0: [tof(0.03), tof(0.03), tof(0.03), tof(0.03)], 1: [tof(0.05), tof(0.05), tof(0.05), tof(0.05)]},
    LowG: {0: [tof(0.09), tof(0.09), tof(0.09), tof(0.09)], 1: [tof(0.1), tof(0.1), tof(0.1), tof(0.1)]},
    Wind: {0: [tof(0.09), tof(0.09), tof(0.09), tof(0.09)], 1: [tof(0.1), tof(0.1), tof(0.1), tof(0.1)]},
}

Scenes = {
    'Star': Star, 'Ice': Ice, 'Water': Water, 'Wind': Wind, 'LowG': LowG
}

#endregion

#region YSet

AccsY = {
    Normal: (
        [-0.06, -0.25, -0.34, -0.08, -0.31, -0.34],
        [-0.34, -0.34, -0.34, -0.25, -0.34, -0.34],
    ),
    LowG: (
        [-0.012, -0.05, -0.068, -0.016, -0.062, -0.062],
        [-0.068, -0.068, -0.068, -0.05, -0.068, -0.068],
    ),
    Water: (
        [-0.043, -0.027, -0.027, -0.027, -0.027, -0.027],
        [-0.043, -0.027, -0.027, -0.027, -0.027, -0.027],
    ),
}

SpeedY = {
    Normal: ([3.568, 3.748, 3.808, 3.868], [3.288, 3.468, 3.528, 3.588]),
    LowG: ([2.5276, 2.6536, 2.688, 2.688], [2.4716, 2.5976, 2.632, 2.632]),
    Water: ([1.25, 1.25, 1.25, 1.25], [1.25, 1.25, 1.25, 1.25]),
}

max_speed_y = {
    Normal: tof(-4.0),
    LowG: tof(-2.0),
    Water: tof(-1.5),
}

# -0.15 や 0.3 は 2進数で厳密表現できないため、float32 境界値として保持する
Borders_y = {
    Normal: [tof(-3.0), tof(-0.15), tof(0.3), tof(1.5), tof(2.5)],
    LowG: [tof(-3.0), tof(-0.15), tof(0.3), tof(1.5), tof(2.5)],
    Water: [tof(0.0), tof(0.0), tof(0.0), tof(0.0), tof(0.0)],
}

JumpX_Borders = (tof(0.7), tof(1.5), tof(2.8))

#endregion


def _step_x(pos_x, speed, cmd_input, direction, scene_id):
    pos_x = tof(pos_x)
    speed = tof(speed)
    border = Borders_x[scene_id]

    if cmd_input is not None:
        move_type = cmd_input % 100
        slow = (move_type == 1 or move_type == 3) if scene_id != Water else (move_type == 1 or move_type == 2)
        groundmove = move_type == 3 or move_type == 4
        maximum = max_speed_x[scene_id][slow]

        a = AccsX[scene_id].get(move_type, None)
        if a is not None:
            is_reverse = (speed * direction < 0) and (move_type % 50 != 0)
            if is_reverse:
                a = Reverse_Acc[scene_id][groundmove]

            s = abs(speed)
            if s <= border[0]:
                zone = 0
            elif s <= border[1]:
                zone = 1
            elif s <= border[2]:
                zone = 2
            else:
                zone = 3

            if not direction:
                # C# の (float)(xs + BAcc * d) と d * xs <= 0 -> 0.0f に一致（-0.0 を防ぐ）
                d = 1.0 if speed > 0 else (-1.0 if speed < 0 else 0.0)
                new_speed = tof(float(speed) - float(a[zone]) * d)
                if d * float(new_speed) <= 0.0:
                    speed = tof(0.0)
                else:
                    speed = new_speed
            elif is_reverse:
                # C# の xs = (float)(xs + (isGround ? 0.1f : 0.09f) * d) に合わせ float32 同士で演算
                speed = tof(speed + tof(a[zone]) * tof(direction))
            else:
                # C# の xs = (float)(xs + AccList[zone] * d) に合わせ float64 で加算後に float32 へ丸める
                speed = tof(float(speed) + float(a[zone]) * float(direction))

            if abs(speed) > maximum and speed * direction > 0:
                speed = maximum if speed > 0 else -maximum

    # C# の xp = (float)(xp + xs) に合わせ float32 同士で加算（Wind は速度を変更せず変位のみ +1f）
    pos_x = tof(pos_x + speed)
    if scene_id == Wind:
        pos_x = tof(pos_x + tof(1.0))

    return pos_x, speed


def _step_y(spd_x, pos_y, speed_y, cmd_input, scene_id, jumping):
    spd_x = tof(spd_x)
    pos_y = tof(pos_y)
    speed_y = tof(speed_y)
    jump_while_fall = False
    maximum = max_speed_y.get(scene_id, max_speed_y[Normal])
    border = Borders_y.get(scene_id, Borders_y[Normal])

    if cmd_input is not None:
        if_jump = cmd_input // 100 == 1
        ground_com = 3 <= cmd_input <= 100
        if ground_com:
            speed_y = tof(0.0)
            jumping = False
            pos_y = tof(pos_y + speed_y)
            return pos_y, speed_y, jumping

        if not jumping and if_jump:
            jump_table = SpeedY.get(scene_id, SpeedY[Normal])
            s = abs(spd_x)
            if s < JumpX_Borders[0]:
                zone = 0
            elif s < JumpX_Borders[1]:
                zone = 1
            elif s < JumpX_Borders[2]:
                zone = 2
            else:
                zone = 3
            speed_y = tof(jump_table[cmd_input == 103 or cmd_input == 104][zone])
            jumping = True
            pos_y = tof(pos_y + speed_y)
            return pos_y, speed_y, jumping
        elif scene_id == Water and if_jump:
            jump_while_fall = True

        a = AccsY.get(scene_id, AccsY[Normal])
        if a is not None:
            s = speed_y
            if s <= border[0]:
                zone = 0
            elif s <= border[1]:
                zone = 1
            elif s <= border[2]:
                zone = 2
            elif s <= border[3]:
                zone = 3
            elif s <= border[4]:
                zone = 4
            else:
                zone = 5

            speed_y = tof(float(speed_y) + float(a[not if_jump][5 - zone]))
            if speed_y < maximum:
                speed_y = maximum

    if jump_while_fall:
        speed_y = tof(speed_y + tof(1.0))
    pos_y = tof(pos_y + speed_y)
    return pos_y, speed_y, jumping


def Calculate_x(pos_x, speed, inputs, scene):
    pos_x = tof(pos_x)
    speed = tof(speed)
    scene_id = Scenes.get(scene, Normal)
    spd_x_his = [speed]
    pos_x_his = [pos_x]
    for i in range(0, len(inputs), 2):
        cmd_input, direction, frame = inputs[i][0], inputs[i][1], inputs[i + 1]
        for _ in range(frame):
            pos_x, speed = _step_x(pos_x, speed, cmd_input, direction, scene_id)
            spd_x_his.append(speed)
            pos_x_his.append(pos_x)
    return pos_x_his, spd_x_his


def Calculate_y(pos_y, speed_x_his, speed_y, inputs, scene):
    pos_y = tof(pos_y)
    speed_y = tof(speed_y)
    jumping = False
    scene_id = Scenes.get(scene, Normal)
    spd_y_his = [speed_y]
    pos_y_his = [pos_y]
    t = -1
    for i in range(0, len(inputs), 2):
        cmd_input, frame = inputs[i][0], inputs[i + 1]
        for _ in range(frame):
            t += 1
            pos_y, speed_y, jumping = _step_y(speed_x_his[t], pos_y, speed_y, cmd_input, scene_id, jumping)
            spd_y_his.append(speed_y)
            pos_y_his.append(pos_y)
    return pos_y_his, spd_y_his


def pose(command, speed_his_x, speed_his_y, skin):
    pose_his = [('Stand', 1)]
    isground = True
    dir = 1
    for i in range(0, len(command), 2):
        com = command[i]
        frame = command[i + 1]

        for _ in range(frame):
            if com[2] == 1:
                pose_mid = ('Jump', 'Fall', 'Swim', 'Swim')[(speed_his_y[i // 2] < 0) + 2 * (skin == 'Water')]
                if isground:
                    dir = com[1]
                    isground = False
                pose_his.append((pose_mid, dir))
            elif com[2] == 2:
                isground = True
                dir = com[1]
                pose_gra = 'Run' if not speed_his_x[i] else 'Stand'
                pose_his.append((pose_gra, dir))
            elif com[2] == 3:
                isground = True
                dir = 1 * np.sign(speed_his_x[i]) if com[0] == 52 else -1 * np.sign(speed_his_x[i])
                pose_his.append(('Duck', dir))
    return pose_his


def spike_hispoints(spike_str):
    spike_list = spike_str.split()
    hitpoints = []
    for i in range(0, len(spike_list), 2):
        x, y = 16 * float(spike_list[i]), 16 * float(spike_list[i + 1])
        hitpoints.extend([
            (x + 3.1, y + 16.0), (x + 12.9, y + 16.0),
            (x + 0.1, y + 12.0), (x + 15.9, y + 12.0),
            (x + 0.1, y + 4.0), (x + 15.9, y + 4.0),
            (x + 6.0, y), (x + 10.0, y)
        ])
    return hitpoints


def IfDead(x, y, spike_points):
    for point in spike_points:
        if x < point[0] < x + 16 and y < point[1] < y + 12:
            return True
    return False


def Calculate_x_bfs(pos_x, speed, input, scene):
    scene_id = Scenes.get(scene, Normal)
    cmd_input, direction = input[0], input[1]
    return _step_x(pos_x, speed, cmd_input, direction, scene_id)


def Calculate_y_bfs(spd_x, pos_y, spd_y, input, scene, Jumping):
    scene_id = Scenes.get(scene, Normal)
    cmd_input = input[0]
    return _step_y(spd_x, pos_y, spd_y, cmd_input, scene_id, Jumping)


def Solution(pos_x, spd_x, scene, switch_lim, tar_point, frame_lim, IfSubp):
    pos_x = tof(pos_x)
    spd_x = tof(spd_x)
    queue = deque()
    visited = set()
    queue.append((pos_x, []))
    tar_x = tof(tar_point[0])
    grace = tof(0.0) if IfSubp else tof(0.1)
    one_f32 = tof(1.0)
    half_f32 = tof(0.5)
    zero_f32 = tof(0.0)
    result = []

    def v(t):
        return t[1]

    coms = ((3, 1), (3, -1), (4, 1), (4, -1))
    coms_stop = ((51, 0), (52, 0), (53, 0))

    for _ in range(switch_lim):
        if not queue:
            break
        for _ in range(len(queue)):
            x, his = queue.popleft()
            for com in coms:
                for d in coms_stop:
                    frame = 0
                    while True:
                        frame += 1
                        if frame >= frame_lim:
                            break
                        nx, nsx = Calculate_x(x, zero_f32, (com, frame), scene)
                        new_x = nx[-1]
                        new_sx = nsx[-1]
                        # C# の xs != 0.0f に合わせ、厳密に 0.0f になるまでブレーキを続ける
                        while round(new_sx, 4) != 0:
                            new_x, new_sx = Calculate_x_bfs(new_x, new_sx, d, scene)
                        if new_x in visited:
                            continue

                        # trim
                        if (
                            (new_x > tof(tof(tar_x + grace) + one_f32) or tof(pos_x - half_f32) > new_x)
                            and tar_x > pos_x
                        ) or (
                            (tof(tof(tar_x - grace) - one_f32) > new_x or tof(new_x - half_f32) > pos_x)
                            and tar_x < pos_x
                        ):
                            break
                        if tof(tar_x - grace) <= new_x <= tof(tar_x + grace):
                            result.append((his + [com] * frame + [d], abs(tof(tar_x - new_x))))
                        visited.add(new_x)
                        queue.append((new_x, his + [com] * frame + [d]))
    if len(result) > 0:
        result.sort(key=v, reverse=False)
        return [tuple(i[0]) for i in result]
    return None


def Solution_Beam(pos_x, spd_x, pos_y, spd_y, scene, map_str, switch_lim, tar_point, frame_lim, BEAM_WIDTH=500):
    # 状態: (x, sx, y, sy, history, switch_count, jumping)
    pos_x = tof(pos_x)
    spd_x = tof(spd_x)
    pos_y = tof(pos_y)
    spd_y = tof(spd_y)
    current_beam = [(pos_x, spd_x, pos_y, spd_y, [], 0, False)]
    visited = set()
    spike_map = spike_hispoints(map_str)
    tar_x, tar_y = tof(tar_point[0]), tof(tar_point[1])
    sixteen_f32 = tof(16.0)
    twelve_f32 = tof(12.0)
    minus_32_f32 = tof(-32.0)
    coms_jump = ((0, 1), (1, 1), (1, -1), (2, 1), (2, -1), (101, 1), (101, -1), (102, 1), (102, -1), (150, 1))
    coms_notjump = coms_jump + ((3, 1), (3, -1), (4, 1), (4, -1), (51, 0), (52, 0), (53, 0))

    for frame in range(frame_lim):
        next_candidates = []
        for x, sx, y, sy, his, switch, jumping in current_beam:
            # ゴール判定 (マリオの16x12ヒットボックス内にターゲットが入ったか)
            if x <= tar_x <= tof(x + sixteen_f32) and y <= tar_y <= tof(y + twelve_f32):
                return his

            coms = coms_jump if jumping else coms_notjump
            for com in coms:
                nx, nsx = Calculate_x_bfs(x, sx, com, scene)
                ny, nsy, njump = Calculate_y_bfs(sx, y, sy, com, scene, jumping)

                # 画面外・トゲ死亡の枝刈り
                if ny < minus_32_f32 or IfDead(nx, ny, spike_map):
                    continue

                # 切り替え数の上限チェック
                new_switch = switch + (1 if len(his) > 0 and his[-1] != com else 0)
                if new_switch > switch_lim:
                    continue

                # 状態空間の量子化 (Subpixel Quantization) で枝刈り
                state_key = (
                    int(round(float(nx) * 4)),
                    int(round(float(nsx) * 10)),
                    int(round(float(ny) * 4)),
                    int(round(float(nsy) * 10)),
                    njump,
                )
                if state_key in visited:
                    continue
                visited.add(state_key)

                # ゴールまでの推定距離 (ヒューリスティック)
                h_dist = abs(float(tar_x) - float(nx)) + abs(float(tar_y) - float(ny))
                next_candidates.append((h_dist, nx, nsx, ny, nsy, his + [com], new_switch, njump))

        if not next_candidates:
            break

        # 推定距離順にソートして上位 BEAM_WIDTH 個だけを残す
        next_candidates.sort(key=lambda item: item[0])
        current_beam = [item[1:] for item in next_candidates[:BEAM_WIDTH]]

    return None
