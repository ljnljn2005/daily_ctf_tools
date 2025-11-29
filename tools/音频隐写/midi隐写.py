"""
MIDI隐写提取工具
从MIDI文件中提取隐藏的数据（LSB隐写术）
"""

# 定义工具参数
TOOL_PARAMS = [
    {
        'name': 'midi_file',
        'label': 'MIDI文件',
        'type': 'file',
        'default': ''
    },
    {
        'name': 'output_file',
        'label': '输出文件（可选）',
        'type': 'text',
        'default': ''
    }
]

def main(midi_file, output_file=''):
    """
    从MIDI文件中提取隐藏的数据
    :param midi_file: MIDI文件路径
    :param output_file: 输出文件路径（可选）
    """
    try:
        import mido
        
        print(f"正在分析MIDI文件: {midi_file}")
        
        # 读取MIDI文件
        mid = mido.MidiFile(midi_file)
        
        binary_data = []
        note_count = 0
        
        # 遍历所有轨道中的音符消息
        for track in mid.tracks:
            for msg in track:
                if msg.type == 'note_on':
                    # 提取速度值的最低有效位(LSB)
                    velocity = msg.velocity
                    lsb = velocity & 1
                    binary_data.append(str(lsb))
                    note_count += 1
        
        print(f"共处理了 {note_count} 个音符事件")
        
        if not binary_data:
            print("未找到任何音符事件，无法提取数据")
            return
        
        # 将二进制数据组合成字符串
        binary_str = ''.join(binary_data)
        print(f"提取的二进制数据长度: {len(binary_str)} 位")
        
        # 将二进制字符串转换为字节
        # 确保长度是8的倍数
        padding = len(binary_str) % 8
        if padding != 0:
            binary_str += '0' * (8 - padding)
            print(f"补零 {8-padding} 位使数据长度成为8的倍数")
        
        # 按每8位分割并转换为字节
        bytes_list = []
        for i in range(0, len(binary_str), 8):
            if i + 8 <= len(binary_str):
                byte_val = int(binary_str[i:i+8], 2)
                bytes_list.append(byte_val)
        
        # 转换为字节串
        extracted_data = bytes(bytes_list)
        print(f"提取的数据大小: {len(extracted_data)} 字节")
        
        # 尝试以文本形式显示数据
        try:
            text_data = extracted_data.decode('utf-8')
            print("提取的文本内容:")
            print("-" * 40)
            print(text_data)
            print("-" * 40)
        except UnicodeDecodeError:
            print("数据似乎不是UTF-8编码的文本")
        
        # 如果指定了输出文件，则保存数据
        if output_file:
            try:
                with open(output_file, 'wb') as f:
                    f.write(extracted_data)
                print(f"提取的数据已保存到: {output_file}")
            except Exception as e:
                print(f"保存文件时出错: {str(e)}")
        else:
            # 如果没有指定输出文件，尝试以十六进制形式显示前几字节
            print("数据的十六进制表示 (前32字节):")
            hex_data = extracted_data[:32].hex()
            for i in range(0, len(hex_data), 32):
                print(hex_data[i:i+32])
            
            if len(extracted_data) > 32:
                print("... (数据过长，仅显示前32字节)")
        
        return extracted_data
        
    except ImportError:
        print("错误: 缺少mido库，请安装: pip install mido")
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{midi_file}'")
    except Exception as e:
        print(f"处理过程中发生错误: {str(e)}")

# 当直接运行此脚本时执行（可选）
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        midi_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else ''
        main(midi_file, output_file)
    else:
        print("用法: python midi_steganography.py <midi文件> [输出文件]")