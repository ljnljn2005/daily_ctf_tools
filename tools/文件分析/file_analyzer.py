"""
文件分析工具
演示如何处理文件输入的工具
"""

# 定义工具参数
TOOL_PARAMS = [
    {
        'name': 'file_path',
        'label': '选择文件',
        'type': 'file',
        'default': ''
    },
    {
        'name': 'analysis_type',
        'label': '分析类型',
        'type': 'select',
        'options': ['文件大小', '行数统计', '词频分析'],
        'default': '文件大小'
    }
]

def main(file_path, analysis_type):
    """
    主函数
    :param file_path: 文件路径
    :param analysis_type: 分析类型
    """
    try:
        if not file_path:
            print("请选择一个文件")
            return
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if analysis_type == '文件大小':
            import os
            size = os.path.getsize(file_path)
            print(f"文件大小: {size} 字节")
            
        elif analysis_type == '行数统计':
            lines = content.count('\n') + 1 if content else 0
            print(f"总行数: {lines}")
            
        elif analysis_type == '词频分析':
            # 简单的词频分析
            words = content.split()
            word_count = {}
            for word in words:
                # 移除标点符号并转为小写
                clean_word = ''.join(c for c in word if c.isalnum()).lower()
                if clean_word:
                    word_count[clean_word] = word_count.get(clean_word, 0) + 1
            
            # 显示前10个最常见的词
            sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:10]
            print("词频分析结果 (前10个):")
            for word, count in sorted_words:
                print(f"{word}: {count}")
                
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{file_path}'")
    except Exception as e:
        print(f"处理文件时出错: {str(e)}")

# 当直接运行此脚本时执行（可选）
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:
        file_path = sys.argv[1]
        analysis_type = sys.argv[2]
        main(file_path, analysis_type)
    else:
        print("用法: python file_analyzer.py <文件路径> <分析类型>")