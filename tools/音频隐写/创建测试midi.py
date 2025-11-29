"""
创建测试用MIDI文件，其中包含隐藏数据
"""

# 定义工具参数
TOOL_PARAMS = [
    {
        'name': 'output_file',
        'label': '输出MIDI文件',
        'type': 'text',
        'default': 'test_files/test.mid'
    },
    {
        'name': 'hidden_message',
        'label': '隐藏消息',
        'type': 'text',
        'default': 'Hello, World! This is a hidden message.'
    }
]

def main(output_file, hidden_message):
    """
    创建一个包含隐藏消息的测试MIDI文件
    :param output_file: 输出MIDI文件路径
    :param hidden_message: 要隐藏的消息
    """
    try:
        import mido
        import os
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        print(f"创建MIDI文件: {output_file}")
        print(f"隐藏消息: {hidden_message}")
        
        # 将消息转换为二进制
        message_bytes = hidden_message.encode('utf-8')
        binary_str = ''.join(format(byte, '08b') for byte in message_bytes)
        print(f"二进制数据: {binary_str}")
        
        # 创建MIDI文件
        mid = mido.MidiFile()
        track = mido.MidiTrack()
        mid.tracks.append(track)
        
        # 添加一些初始事件
        track.append(mido.MetaMessage('set_tempo', tempo=500000, time=0))
        
        # 将二进制数据嵌入到音符的velocity中
        bit_index = 0
        for i in range(len(binary_str) + 10):  # 多创建一些音符确保足够空间
            if bit_index < len(binary_str):
                # 取当前位并将其嵌入到velocity中
                bit = int(binary_str[bit_index])
                # 创建一个基础velocity值（例如60），然后加上LSB
                base_velocity = 60
                velocity = base_velocity + bit  # LSB为0或1
                track.append(mido.Message('note_on', channel=0, note=60, velocity=velocity, time=480))
                track.append(mido.Message('note_off', channel=0, note=60, velocity=64, time=480))
                bit_index += 1
            else:
                # 添加额外的音符
                track.append(mido.Message('note_on', channel=0, note=60, velocity=60, time=480))
                track.append(mido.Message('note_off', channel=0, note=60, velocity=64, time=480))
        
        # 保存文件
        mid.save(output_file)
        print(f"MIDI文件已创建: {output_file}")
        print("隐藏消息已嵌入音符的velocity LSB中")
        
    except ImportError:
        print("错误: 缺少mido库，请安装: pip install mido")
    except Exception as e:
        print(f"创建MIDI文件时出错: {str(e)}")

# 当直接运行此脚本时执行
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        output_file = sys.argv[1]
        hidden_message = sys.argv[2] if len(sys.argv) > 2 else "Test Message"
        main(output_file, hidden_message)
    else:
        print("用法: python create_test_midi.py <输出文件> [隐藏消息]")