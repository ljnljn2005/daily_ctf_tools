"""
二进制文件提取工具
用于从原始数据中提取嵌入的文件（如PDF等）
"""

# 定义工具参数
TOOL_PARAMS = [
    {
        'name': 'input_file',
        'label': '输入文件',
        'type': 'file',
        'default': ''
    },
    {
        'name': 'file_signature',
        'label': '文件签名(十六进制)',
        'type': 'text',
        'default': '25504446'  # PDF文件签名
    },
    {
        'name': 'output_dir',
        'label': '输出目录',
        'type': 'text',
        'default': './extracted_files'
    }
]

def main(input_file, file_signature, output_dir):
    """
    主函数，用于提取嵌入在原始数据中的文件
    :param input_file: 包含嵌入文件的原始文件
    :param file_signature: 要查找的文件签名（十六进制字符串）
    :param output_dir: 提取文件的输出目录
    """
    import os
    import binascii
    
    if not input_file:
        print("错误: 请选择输入文件")
        return
    
    try:
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 将十六进制签名转换为字节
        signature_bytes = binascii.unhexlify(file_signature)
        print(f"正在搜索签名: {file_signature}")
        print(f"对应的字节: {signature_bytes}")
        
        # 读取输入文件
        with open(input_file, 'rb') as f:
            data = f.read()
        
        print(f"输入文件大小: {len(data)} 字节")
        
        # 查找文件签名
        found_positions = []
        start = 0
        while True:
            pos = data.find(signature_bytes, start)
            if pos == -1:
                break
            found_positions.append(pos)
            start = pos + 1
            print(f"在位置 {pos} 找到签名")
        
        if not found_positions:
            print("未找到指定的文件签名")
            return
        
        print(f"总共找到 {len(found_positions)} 个匹配项")
        
        # 提取文件
        extracted_count = 0
        for i, pos in enumerate(found_positions):
            # 简单的文件结束检测（此处仅为演示，实际应用中可能需要更复杂的逻辑）
            # 对于PDF文件，我们可以查找EOF标记
            eof_pos = data.find(b'%%EOF', pos)
            if eof_pos != -1:
                # 找到EOF，提取文件
                file_data = data[pos:eof_pos + 5]  # 包括EOF标记
            else:
                # 没有找到EOF，提取从当前位置到文件结尾的所有内容
                file_data = data[pos:]
            
            # 生成输出文件名
            output_filename = os.path.join(output_dir, f"extracted_file_{i+1}.bin")
            
            # 写入提取的文件
            with open(output_filename, 'wb') as f:
                f.write(file_data)
            
            print(f"已提取文件: {output_filename} ({len(file_data)} 字节)")
            extracted_count += 1
        
        print(f"提取完成，共提取 {extracted_count} 个文件到目录: {output_dir}")
        
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{input_file}'")
    except binascii.Error:
        print(f"错误: 无效的十六进制签名 '{file_signature}'")
    except Exception as e:
        print(f"处理文件时出错: {str(e)}")

# 当直接运行此脚本时执行（可选）
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4:
        input_file = sys.argv[1]
        file_signature = sys.argv[2]
        output_dir = sys.argv[3]
        main(input_file, file_signature, output_dir)
    else:
        print("用法: python binary_extractor.py <输入文件> <文件签名> <输出目录>")