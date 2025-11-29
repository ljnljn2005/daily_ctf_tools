"""
示例工具：文本处理工具
此工具演示了如何在框架中创建带有参数的工具
"""

# 定义工具参数
TOOL_PARAMS = [
    {
        'name': 'text',
        'label': '输入文本',
        'type': 'textarea',
        'default': '在此输入要处理的文本...'
    },
    {
        'name': 'operation',
        'label': '操作类型',
        'type': 'select',
        'options': ['转大写', '转小写', '统计字符数', '反转文本'],
        'default': '转大写'
    }
]

def main(text, operation):
    """
    主函数，会被框架调用
    :param text: 输入的文本
    :param operation: 要执行的操作
    """
    if operation == '转大写':
        result = text.upper()
    elif operation == '转小写':
        result = text.lower()
    elif operation == '统计字符数':
        result = f"字符数: {len(text)}\n行数: {len(text.splitlines())}"
    elif operation == '反转文本':
        result = text[::-1]
    else:
        result = "未知操作"
    
    print(f"操作: {operation}\n结果:\n{result}")
    return result

# 当直接运行此脚本时执行（可选）
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:
        text = sys.argv[1]
        operation = sys.argv[2]
        main(text, operation)
    else:
        print("用法: python text_processor.py <文本> <操作>")