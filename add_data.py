import cv2
import numpy as np
import os
import json
import mediapipe as mp
from PIL import ImageFont, ImageDraw, Image

mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils

# 配置文件路径
ACTIONS_FILE = './data/actions.json'  # 保存动作列表的文件
DATA_PATH = '手势数据集'


def mediapipe_detection(image, model):
    """MediaPipe检测"""
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image.flags.writeable = False
    results = model.process(image)
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    return image, results


def draw_styled_landmarks(image, results):
    """绘制关键点"""
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                                  mp_drawing.DrawingSpec(color=(121, 22, 76), thickness=2, circle_radius=2),
                                  mp_drawing.DrawingSpec(color=(121, 44, 250), thickness=2, circle_radius=2))

    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
                                  mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                                  mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2))


def extract_keypoints(results):
    """提取关键点坐标"""
    # 左手关键点: 21个点 * 3
    lh = np.array([[res.x, res.y, res.z] for res in
                   results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21 * 3)

    # 右手关键点: 21个点 * 3
    rh = np.array([[res.x, res.y, res.z] for res in
                   results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(
        21 * 3)

    return np.concatenate([lh, rh])


def load_actions():
    """从文件加载已有的动作列表"""
    if os.path.exists(ACTIONS_FILE):
        try:
            with open(ACTIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('actions', [])
        except Exception as e:
            print(f"加载动作文件时出错: {e}")
            return []
    return []


def save_actions(actions):
    """保存动作列表到文件"""
    try:
        with open(ACTIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump({'actions': actions}, f, ensure_ascii=False, indent=2)
        print(f"动作列表已保存到: {ACTIONS_FILE}")
    except Exception as e:
        print(f"保存动作文件时出错: {e}")


def get_user_input():
    """获取用户输入"""
    print("\n" + "=" * 50)
    print("手势数据采集系统")
    print("=" * 50)

    # 加载已有动作
    existing_actions = load_actions()
    if existing_actions:
        print(f"已有动作: {existing_actions}")
    else:
        print("没有找到已有的动作列表，将创建新的动作列表")

    # 获取新动作
    new_actions_input = input("\n请输入要添加的新动作（多个动作用逗号分隔）: ").strip()
    if not new_actions_input:
        print("没有输入新动作，程序退出")
        return None, None

    new_actions = [action.strip() for action in new_actions_input.split(',') if action.strip()]

    # 检查是否有重复动作
    existing_set = set(existing_actions)
    new_actions_unique = []
    duplicates = []

    for action in new_actions:
        if action in existing_set:
            duplicates.append(action)
        else:
            new_actions_unique.append(action)

    if duplicates:
        print(f"\n注意: 以下动作已存在，但会继续采集数据: {duplicates}")
        response = input("是否继续采集这些动作的数据？(y/n): ")
        if response.lower() != 'y':
            print("取消采集重复动作")
            new_actions = [a for a in new_actions if a not in duplicates]

    # 合并所有要采集的动作
    all_actions_to_collect = new_actions_unique + duplicates
    if not all_actions_to_collect:
        print("没有要采集的动作")
        return None, None

    # 获取每个动作的序列数量
    try:
        no_sequences = int(input(f"\n请输入每个动作采集的视频序列数量（默认为65）: ") or 65)
    except ValueError:
        print("输入无效，使用默认值65")
        no_sequences = 65

    return all_actions_to_collect, no_sequences


def collect_action_data(action, no_sequences, sequence_length=40):
    """采集单个动作的数据"""
    print(f"\n{'=' * 50}")
    print(f"正在采集动作: {action}")
    print(f"{'=' * 50}")

    # 确保动作文件夹存在
    action_path = os.path.join(DATA_PATH, action)
    os.makedirs(action_path, exist_ok=True)

    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        # 循环每个序列
        for sequence in range(no_sequences):
            print(f"采集序列: {sequence + 1}/{no_sequences}")

            # 检查是否已存在完整序列
            sequence_dir = os.path.join(DATA_PATH, action, str(sequence))

            # 检查是否已存在sequence_length个npy文件
            if os.path.exists(sequence_dir):
                npy_files = [f for f in os.listdir(sequence_dir) if f.endswith('.npy')]
                if len(npy_files) >= sequence_length:
                    print(f"跳过已存在的序列: {sequence_dir} (已有{len(npy_files)}个文件)")
                    continue

            # 确保文件夹存在
            os.makedirs(sequence_dir, exist_ok=True)

            # 循环采集每一帧
            for frame_num in range(sequence_length):
                # 读取帧
                ret, frame = cap.read()
                if not ret:
                    print("错误: 无法读取帧")
                    break

                # 进行检测
                image, results = mediapipe_detection(frame, holistic)

                # 绘制关键点
                draw_styled_landmarks(image, results)

                # 显示采集状态
                if frame_num == 0:
                    # 第一帧显示开始采集提示
                    img_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                    draw = ImageDraw.Draw(img_pil)

                    # 绘制中文文本
                    try:
                        draw.text((120, 200), '开始采集', font=font, fill=(0, 255, 0))
                        draw.text((15, 12), f'收集 {action} 视频编号 {sequence + 1}', font=font, fill=(0, 0, 255))
                        draw.text((15, 50), f'帧: {frame_num + 1}/{sequence_length}', font=font, fill=(255, 0, 0))
                    except:
                        # 如果中文字体失败，使用OpenCV的英文
                        cv2.putText(image, f'Starting Collection: {action} Sequence {sequence + 1}',
                                    (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                    image = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
                    cv2.imshow('手语数据采集', image)
                    cv2.waitKey(1000)  # 等待1秒

                else:
                    # 其他帧显示进度
                    img_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                    draw = ImageDraw.Draw(img_pil)

                    try:
                        draw.text((15, 12), f'收集 {action} 视频编号 {sequence + 1}', font=font, fill=(0, 0, 255))
                        draw.text((15, 50), f'帧: {frame_num + 1}/{sequence_length}', font=font, fill=(255, 0, 0))
                    except:
                        cv2.putText(image,
                                    f'Collecting: {action} Seq {sequence + 1} Frame {frame_num + 1}/{sequence_length}',
                                    (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                    image = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
                    cv2.imshow('手语数据采集', image)

                # 提取并保存关键点
                keypoints = extract_keypoints(results)

                # 确保关键点数组有正确的形状
                if keypoints is not None and len(keypoints) > 0:
                    # 保存为.npy文件
                    npy_filename = f"{frame_num}.npy"
                    npy_path = os.path.join(sequence_dir, npy_filename)
                    np.save(npy_path, keypoints)

                    # 显示已保存的文件
                    if (frame_num + 1) % 10 == 0:  # 每10帧显示一次
                        print(f"  已保存 {frame_num + 1}/{sequence_length} 帧")
                else:
                    print(f"  警告: 帧 {frame_num + 1} 没有检测到关键点")

                # 检查按键
                key = cv2.waitKey(10) & 0xFF
                if key == ord('q'):  # 按q退出
                    return False
                elif key == ord('p'):  # 按p暂停
                    print("暂停中... 按任意键继续")
                    cv2.waitKey(0)
                elif key == ord('s'):  # 按s跳过当前序列
                    print(f"跳过序列 {sequence}")
                    break
                elif key == ord('a'):  # 按a跳过当前动作
                    print(f"跳过动作 {action}")
                    return True

        print(f"完成采集动作: {action}")
        return True


def main(actions_to_collect, no_sequences):
    global cap, font

    # 确保主目录存在
    if not os.path.exists(DATA_PATH):
        os.makedirs(DATA_PATH)

    # 加载中文字体
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/simhei.ttf", 30)
    except:
        font = ImageFont.load_default()
        print("警告: 使用默认字体，可能不支持中文")

    # 获取用户输入
    if not actions_to_collect or not no_sequences:
        return 0

    # 设置序列长度
    sequence_length = 40

    # 开始采集数据
    cap = cv2.VideoCapture(0)

    # 检查摄像头是否打开成功
    if not cap.isOpened():
        print("错误: 无法打开摄像头")
        return

    # 设置摄像头分辨率
    cap.set(3, 1280)  # 宽度
    cap.set(4, 720)  # 高度

    print(f"\n开始采集数据...")
    print(f"采集动作: {actions_to_collect}")
    print(f"每个动作序列数: {no_sequences}")
    print(f"每个序列帧数: {sequence_length}")
    print("按 'q' 退出, 'p' 暂停, 's' 跳过当前序列, 'a' 跳过当前动作")
    print("-" * 50)

    # 采集每个动作的数据
    for action in actions_to_collect:
        action_path = os.path.join(DATA_PATH, action)
        sequence_count=0
        if os.path.exists(action_path):
            sequence_count = len([f for f in os.listdir(action_path)
                                      if os.path.isdir(os.path.join(action_path, f)) and f.isdigit()])

        if not collect_action_data(action, no_sequences+sequence_count, sequence_length):
            break

    # 释放资源
    cap.release()
    cv2.destroyAllWindows()

    # 更新动作列表
    existing_actions = load_actions()
    updated_actions = list(set(existing_actions + actions_to_collect))

    if updated_actions != existing_actions:
        print(f"\n更新动作列表:")
        print(f"原始动作: {existing_actions}")
        print(f"新增动作: {actions_to_collect}")
        print(f"更新后动作: {updated_actions}")

        save_actions(updated_actions)
    else:
        print(f"\n动作列表无变化: {existing_actions}")

    # 统计采集的数据
    print("\n" + "=" * 50)
    print("数据采集完成！")
    print(f"数据保存在: {os.path.abspath(DATA_PATH)}")
    print("\n数据统计:")

    total_sequences = 0
    for action in actions_to_collect:
        action_path = os.path.join(DATA_PATH, action)
        if os.path.exists(action_path):
            sequences = [d for d in os.listdir(action_path) if os.path.isdir(os.path.join(action_path, d))]
            sequence_count = len(sequences)
            total_sequences += sequence_count
            print(f"{action}: {sequence_count} 个序列")

    print(f"\n总计: {len(actions_to_collect)} 个动作, {total_sequences} 个序列")
    print("=" * 50)
    return 1


