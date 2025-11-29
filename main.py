import os
import sys
import importlib.util
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import subprocess
import json
from pathlib import Path
import platform

# 启用高DPI支持
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except:
    pass

# 导入拖拽支持库
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_SUPPORTED = True
except ImportError:
    DND_SUPPORTED = False
    print("注意: 未安装tkinterdnd2库，拖拽功能不可用。请运行 'pip install tkinterdnd2' 安装。")


class ToolFramework:
    def __init__(self, root):
        self.root = root
        self.root.title("小工具集合框架")
        self.root.geometry("1000x700")  # 增大窗口尺寸
        
        # 工具列表
        self.tools = {}
        self.current_tool = None
        
        # 创建界面
        self.create_widgets()
        
        # 绑定拖拽事件
        self.bind_drop_events()
        
        # 加载工具
        self.load_tools()
    
    def create_widgets(self):
        # 设置样式
        style = ttk.Style()
        style.configure("TLabelframe.Label", font=("微软雅黑", 10, "bold"))
        style.configure("TButton", font=("微软雅黑", 9))
        style.configure("TLabel", font=("微软雅黑", 9))
        style.configure("TCombobox", font=("微软雅黑", 9))
        style.configure("TEntry", font=("微软雅黑", 9))
        
        # 创建菜单栏
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        
        # 主框架
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=tk.NSEW)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 工具信息显示区域
        tool_info_frame = ttk.LabelFrame(main_frame, text="当前工具信息", padding="15")
        tool_info_frame.grid(row=0, column=0, columnspan=2, sticky=tk.EW, pady=(0, 15))
        tool_info_frame.columnconfigure(1, weight=1)
        
        ttk.Label(tool_info_frame, text="当前工具:").grid(row=0, column=0, sticky=tk.W)
        self.current_tool_label = ttk.Label(tool_info_frame, text="未选择工具", font=("微软雅黑", 9, "bold"))
        self.current_tool_label.grid(row=0, column=1, sticky=tk.W, padx=(15, 0))
        
        # 刷新按钮
        refresh_btn = ttk.Button(tool_info_frame, text="🔄 刷新工具列表", command=self.load_tools)
        refresh_btn.grid(row=0, column=2, padx=(15, 0))
        
        # 参数输入区域
        self.param_frame = ttk.LabelFrame(main_frame, text="参数设置", padding="15")
        self.param_frame.grid(row=1, column=0, columnspan=2, sticky=tk.NSEW, pady=(0, 15))
        self.param_frame.columnconfigure(1, weight=1)
        self.param_frame.rowconfigure(0, weight=1)
        
        # 动态参数控件将在这里添加
        self.param_widgets = []
        
        # 控制按钮区域
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=2, column=0, sticky=tk.NSEW, pady=(0, 15))
        control_frame.columnconfigure(0, weight=1)
        control_frame.rowconfigure(1, weight=1)
        
        # 运行按钮
        run_frame = ttk.Frame(control_frame)
        run_frame.grid(row=0, column=0, sticky=tk.EW, pady=(0, 15))
        run_frame.columnconfigure(1, weight=1)
        
        self.run_btn = ttk.Button(run_frame, text="▶ 运行工具", command=self.run_tool)
        self.run_btn.grid(row=0, column=0, padx=(0, 15))
        
        # 导出按钮
        self.export_btn = ttk.Button(run_frame, text="💾 导出结果", command=self.export_result, state=tk.DISABLED)
        self.export_btn.grid(row=0, column=1, sticky=tk.E)
        
        # 结果显示区域
        result_frame = ttk.LabelFrame(control_frame, text="运行结果", padding="10")
        result_frame.grid(row=1, column=0, sticky=tk.NSEW, pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD, width=80, height=20)
        self.result_text.grid(row=0, column=0, sticky=tk.NSEW)
        
        # 设置滚动条
        result_scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_text.yview)
        result_scrollbar.grid(row=0, column=1, sticky=tk.NS)
        self.result_text.configure(yscrollcommand=result_scrollbar.set)
    
    def load_tools(self):
        """加载tools目录下的所有Python工具"""
        self.tools = {}
        tools_dir = Path("tools")
        out_tools_dir = Path("out_tools")
        
        if not tools_dir.exists():
            tools_dir.mkdir()
            messagebox.showinfo("提示", "tools目录已创建，请添加工具脚本")
            return
        
        # 清空菜单栏
        self.menubar.delete(0, tk.END)
        
        # 构建菜单结构
        menu_structure = {}
        
        # 递归查找所有Python文件
        for py_file in tools_dir.rglob("*.py"):
            # 计算相对路径
            relative_path = py_file.relative_to(tools_dir)
            parts = relative_path.parts
            
            # 获取工具名（不含扩展名）
            tool_name = py_file.stem
            
            # 构建显示名称
            if len(parts) > 1:
                # 有子目录的情况
                display_name = "/".join(parts[:-1]) + "/" + tool_name
                category = "/".join(parts[:-1])
            else:
                # 直接在tools目录下的情况
                display_name = tool_name
                category = ""
            
            self.tools[display_name] = {
                'path': str(py_file),
                'module': None,
                'category': category,
                'type': 'internal'  # 内部工具
            }
            
            # 构建菜单结构
            if category:
                if category not in menu_structure:
                    menu_structure[category] = []
                menu_structure[category].append({
                    'name': tool_name,
                    'display_name': display_name
                })
            else:
                if '' not in menu_structure:
                    menu_structure[''] = []
                menu_structure[''].append({
                    'name': tool_name,
                    'display_name': display_name
                })
        
        # 查找out_tools目录下的工具
        if out_tools_dir.exists():
            for tool_dir in out_tools_dir.iterdir():
                if tool_dir.is_dir():
                    # 检查是否存在main.py
                    main_py = tool_dir / "main.py"
                    if main_py.exists():
                        # 构建显示名称
                        display_name = f"外部工具/{tool_dir.name}"
                        category = "外部工具"
                        
                        self.tools[display_name] = {
                            'path': str(tool_dir),
                            'main_path': str(main_py),
                            'category': category,
                            'type': 'external'  # 外部工具
                        }
                        
                        # 构建菜单结构
                        if category not in menu_structure:
                            menu_structure[category] = []
                        menu_structure[category].append({
                            'name': tool_dir.name,
                            'display_name': display_name
                        })
        
        # 创建菜单项
        self.create_menus(menu_structure)
        
        # 如果有工具，默认选择第一个
        if self.tools:
            first_tool = list(self.tools.keys())[0]
            self.select_tool(first_tool)

    def create_menus(self, menu_structure):
        """根据结构创建菜单"""
        # 先添加根目录下的工具
        if '' in menu_structure:
            root_menu = tk.Menu(self.menubar, tearoff=0)
            for tool in menu_structure['']:
                root_menu.add_command(
                    label=tool['name'], 
                    command=lambda t=tool['display_name']: self.select_tool(t)
                )
            self.menubar.add_cascade(label="工具", menu=root_menu)
        
        # 添加分类工具作为独立菜单
        for category, tools in menu_structure.items():
            if category != '' and category != '外部工具':  # 跳过根目录和外部工具
                # 创建独立菜单
                category_menu = tk.Menu(self.menubar, tearoff=0)
                for tool in tools:
                    category_menu.add_command(
                        label=tool['name'],
                        command=lambda t=tool['display_name']: self.select_tool(t)
                    )
                self.menubar.add_cascade(label=category, menu=category_menu)
        
        # 特殊处理外部工具，直接运行而不是选择
        if '外部工具' in menu_structure:
            external_menu = tk.Menu(self.menubar, tearoff=0)
            for tool in menu_structure['外部工具']:
                external_menu.add_command(
                    label=tool['name'],
                    command=lambda t=tool['display_name']: self.run_external_tool_directly(t)
                )
            self.menubar.add_cascade(label="外部工具", menu=external_menu)

    def run_external_tool_directly(self, tool_display_name):
        """直接运行外部工具，不经过主界面"""
        if tool_display_name in self.tools:
            tool_info = self.tools[tool_display_name]
            if tool_info.get('type') == 'external':
                try:
                    tool_dir = Path(tool_info['path'])
                    main_py = Path(tool_info['main_path'])
                    
                    # 直接在后台启动进程
                    import subprocess
                    import os
                    
                    # 构建命令
                    cmd = [sys.executable, str(main_py.name)]
                    
                    # 在后台启动进程
                    subprocess.Popen(
                        cmd,
                        cwd=str(tool_dir),
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                        encoding='utf-8'
                    )
                    
                    print(f"已在后台启动外部工具: {tool_display_name}")
                    
                except Exception as e:
                    messagebox.showerror("错误", f"启动外部工具时出错: {str(e)}")

    def select_tool(self, tool_display_name):
        """选择工具"""
        if tool_display_name in self.tools:
            self.current_tool = tool_display_name
            self.current_tool_label.config(text=tool_display_name)
            self.load_tool_params()
    
    def on_tool_selected(self, event=None):
        """当选择工具时触发"""
        # 此方法不再需要，因为我们现在使用菜单选择工具
        pass
    
    def load_tool_params(self):
        """加载选定工具的参数配置"""
        # 清除现有的参数控件
        for widget in self.param_widgets:
            widget.destroy()
        self.param_widgets = []
        
        if not self.current_tool or self.current_tool not in self.tools:
            return
            
        tool_info = self.tools[self.current_tool]
        tool_path = tool_info['path']
        
        try:
            # 尝试导入模块以获取参数信息
            if self.current_tool is not None:
                spec = importlib.util.spec_from_file_location(self.current_tool, tool_path)
                if spec is not None:
                    module = importlib.util.module_from_spec(spec)
                    if module is not None and spec.loader is not None:
                        spec.loader.exec_module(module)
                        
                        # 保存模块引用
                        self.tools[self.current_tool]['module'] = module
                        
                        # 检查是否有参数定义
                        if hasattr(module, 'TOOL_PARAMS'):
                            params = module.TOOL_PARAMS
                            self.create_param_widgets(params)
                        else:
                            # 如果没有定义参数，则添加默认的文本输入框
                            self.create_default_param_widget()
                        return
                        
        except Exception as e:
            # 如果无法导入模块，则添加默认的文本输入框
            pass
            
        self.create_default_param_widget()
    
    def create_param_widgets(self, params):
        """根据参数定义创建控件"""
        for i, param in enumerate(params):
            name = param.get('name', f'param_{i}')
            label = param.get('label', name)
            param_type = param.get('type', 'text')
            default = param.get('default', '')
            
            # 创建标签
            label_widget = ttk.Label(self.param_frame, text=f"{label}:")
            label_widget.grid(row=i, column=0, sticky=tk.W, pady=5)
            self.param_widgets.append(label_widget)
            
            # 创建输入控件
            if param_type == 'file':
                widget_frame = ttk.Frame(self.param_frame)
                widget_frame.grid(row=i, column=1, sticky=tk.EW, pady=5)
                widget_frame.columnconfigure(0, weight=1)
                
                var = tk.StringVar(value=default)
                entry = ttk.Entry(widget_frame, textvariable=var, width=50)
                entry.grid(row=0, column=0, sticky=tk.EW)
                
                browse_btn = ttk.Button(widget_frame, text="浏览...", 
                                       command=lambda v=var: self.browse_file(v))
                browse_btn.grid(row=0, column=1, padx=(10, 0))
                
                setattr(self, f'param_{name}', var)
                self.param_widgets.extend([widget_frame, entry, browse_btn])
                
            elif param_type == 'text':
                var = tk.StringVar(value=default)
                entry = ttk.Entry(self.param_frame, textvariable=var, width=50)
                entry.grid(row=i, column=1, sticky=tk.EW, pady=5)
                self.param_frame.columnconfigure(1, weight=1)
                
                setattr(self, f'param_{name}', var)
                self.param_widgets.extend([entry])
                
            elif param_type == 'textarea':
                entry = scrolledtext.ScrolledText(self.param_frame, width=50, height=8, wrap=tk.WORD)
                entry.insert(tk.END, default)
                entry.grid(row=i, column=1, sticky=tk.NSEW, pady=5)
                # 使用字典存储textarea控件与其对应参数名的关系
                if not hasattr(self, 'textarea_widgets'):
                    self.textarea_widgets = {}
                self.textarea_widgets[name] = entry
                self.param_frame.columnconfigure(1, weight=1)
                self.param_frame.rowconfigure(i, weight=1)
                
                var = tk.StringVar(value=default)
                setattr(self, f'param_{name}', var)
                self.param_widgets.extend([entry])
                
            elif param_type == 'select':
                options = param.get('options', [])
                var = tk.StringVar(value=default if default in options else options[0] if options else '')
                combo = ttk.Combobox(self.param_frame, textvariable=var, values=options, state="readonly", width=47)
                combo.grid(row=i, column=1, sticky=tk.EW, pady=5)
                self.param_frame.columnconfigure(1, weight=1)
                
                setattr(self, f'param_{name}', var)
                self.param_widgets.extend([combo])
    
    def create_default_param_widget(self):
        """创建默认参数输入控件"""
        label = ttk.Label(self.param_frame, text="参数:")
        label.grid(row=0, column=0, sticky=tk.W, pady=5)
        self.param_widgets.append(label)
        
        var = tk.StringVar()
        entry = ttk.Entry(self.param_frame, textvariable=var, width=50)
        entry.grid(row=0, column=1, sticky=tk.EW, pady=5)
        self.param_frame.columnconfigure(1, weight=1)
        
        setattr(self, 'param_input', var)
        self.param_widgets.append(entry)
    
    def browse_file(self, var):
        """浏览文件对话框"""
        filename = filedialog.askopenfilename()
        if filename:
            var.set(filename)
    
    def run_tool(self):
        """运行选中的工具"""
        if not self.current_tool:
            messagebox.showwarning("警告", "请先选择一个工具")
            return
        
        tool_info = self.tools[self.current_tool]
        tool_path = tool_info['path']
        
        # 获取参数值
        params = self.get_param_values()
        
        try:
            # 清空结果区域
            self.result_text.delete(1.0, tk.END)
            
            # 运行工具
            result = self.execute_tool(tool_path, params)
            
            # 显示结果
            if result is not None:
                self.result_text.insert(tk.END, str(result))
            self.result_text.see(tk.END)
            
            # 启用导出按钮
            self.export_btn.config(state=tk.NORMAL)
            self.execution_result = str(result) if result is not None else ""
            
        except Exception as e:
            messagebox.showerror("错误", f"运行工具时出错: {str(e)}")
    
    def get_param_values(self):
        """获取所有参数的当前值"""
        params = {}
        
        if not self.current_tool or self.current_tool not in self.tools:
            return params
        
        tool_info = self.tools[self.current_tool]
        tool_path = tool_info['path']
        
        try:
            # 尝试导入模块以获取参数信息
            if self.current_tool is not None:
                spec = importlib.util.spec_from_file_location(self.current_tool, tool_path)
                if spec is not None:
                    module = importlib.util.module_from_spec(spec)
                    if module is not None and spec.loader is not None:
                        spec.loader.exec_module(module)
                        
                        if hasattr(module, 'TOOL_PARAMS'):
                            for param in module.TOOL_PARAMS:
                                name = param.get('name')
                                param_type = param.get('type', 'text')
                                
                                if hasattr(self, f'param_{name}'):
                                    var = getattr(self, f'param_{name}')
                                    
                                    if param_type == 'textarea':
                                        # 特殊处理文本域 - 从textarea_widgets字典中获取
                                        if hasattr(self, 'textarea_widgets') and name in self.textarea_widgets:
                                            params[name] = self.textarea_widgets[name].get(1.0, tk.END).strip()
                                        elif hasattr(var, 'get'):
                                            # 备用方法：如果找不到控件，则使用var
                                            params[name] = var.get()
                                    else:
                                        # 处理其他类型的参数
                                        if hasattr(var, 'get'):
                                            params[name] = var.get()
            else:
                # 默认参数处理
                if hasattr(self, 'param_input'):
                    params['input'] = getattr(self, 'param_input').get()
                    
        except Exception as e:
            # 出错时返回已收集的参数
            pass
            
        return params
    
    def execute_tool(self, tool_path, params):
        """执行工具脚本"""
        # 检查工具类型
        tool_info = self.tools[self.current_tool]
        tool_type = tool_info.get('type', 'internal')
        
        if tool_type == 'external':
            # 外部工具处理
            return self.execute_external_tool(tool_info, params)
        else:
            # 内部工具处理（原有逻辑）
            # 方法1: 尝试作为模块导入并执行
            try:
                spec = importlib.util.spec_from_file_location("tool_module", tool_path)
                if spec is not None:
                    module = importlib.util.module_from_spec(spec)
                    
                    # 捕获输出
                    import io
                    import sys
                    
                    old_stdout = sys.stdout
                    sys.stdout = captured_output = io.StringIO()
                    
                    try:
                        if module is not None and spec.loader is not None:
                            spec.loader.exec_module(module)
                            if hasattr(module, 'main'):
                                result = module.main(**params)
                                if result is not None:
                                    captured_output.write(str(result))
                            elif hasattr(module, 'run'):
                                result = module.run(**params)
                                if result is not None:
                                    captured_output.write(str(result))
                    finally:
                        sys.stdout = old_stdout
                    
                    return captured_output.getvalue()
            except Exception as e:
                # 方法2: 作为子进程执行
                try:
                    import sys
                    cmd = [sys.executable, tool_path]
                    # 将参数转换为命令行参数
                    for key, value in params.items():
                        cmd.extend([f"--{key}", str(value)])
                    
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    return result.stdout + result.stderr
                except Exception as e2:
                    return f"无法执行工具: {str(e)}\n也无法作为子进程执行: {str(e2)}"

    def execute_external_tool(self, tool_info, params):
        """执行外部工具"""
        try:
            tool_dir = Path(tool_info['path'])
            main_py = Path(tool_info['main_path'])
            
            # 切换到工具目录并执行main.py（在后台运行）
            import subprocess
            import os
            
            # 构建命令
            cmd = [sys.executable, str(main_py.name)]
            
            # 在后台启动进程
            subprocess.Popen(
                cmd,
                cwd=str(tool_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8'
            )
            
            result = f"已在后台启动外部工具:\n"
            result += f"工作目录: {tool_dir}\n"
            result += f"执行命令: python {main_py.name}\n"
            result += "工具已在后台运行，请查看工具自己的窗口界面。\n"
            
            return result
            
        except Exception as e:
            return f"启动外部工具时出错: {str(e)}"
    
    def export_result(self):
        """导出结果到文件"""
        if not hasattr(self, 'execution_result'):
            messagebox.showwarning("警告", "没有可导出的结果")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    if self.execution_result is not None:
                        f.write(str(self.execution_result))
                messagebox.showinfo("成功", f"结果已导出到: {filename}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")

    def bind_drop_events(self):
        """绑定拖拽事件"""
        if DND_SUPPORTED:
            try:
                from tkinterdnd2 import DND_FILES
                # 注册文件拖拽
                self.root.drop_target_register(DND_FILES)
                self.root.dnd_bind('<<Drop>>', self.on_drop)
            except Exception as e:
                print(f"注册拖拽事件失败: {e}")

    def on_drop(self, event):
        """处理文件拖拽释放事件"""
        try:
            # 获取拖拽的文件路径
            if event.data:
                # 处理拖拽的数据
                files = self.root.tk.splitlist(event.data)
                if files:
                    # 如果当前有选中的工具，尝试将第一个文件填入对应的文件参数
                    if self.current_tool and self.current_tool in self.tools:
                        self.fill_file_parameter(files[0])
                    
                    # 在结果区域显示拖拽的文件信息
                    self.result_text.delete(1.0, tk.END)
                    self.result_text.insert(tk.END, "拖拽的文件:\n")
                    for file in files:
                        self.result_text.insert(tk.END, f"  {file}\n")
                    
                    # 启用导出按钮
                    self.export_btn.config(state=tk.NORMAL)
                    self.execution_result = "拖拽的文件:\n" + "\n".join(f"  {file}" for file in files)
        except Exception as e:
            print(f"处理拖拽事件失败: {e}")

    def fill_file_parameter(self, file_path):
        """将文件路径填入当前工具的第一个文件参数"""
        try:
            if not self.current_tool or self.current_tool not in self.tools:
                return
                
            tool_info = self.tools[self.current_tool]
            tool_path = tool_info['path']
            
            # 导入工具模块获取参数信息
            spec = importlib.util.spec_from_file_location(self.current_tool, tool_path)
            if spec is not None:
                module = importlib.util.module_from_spec(spec)
                if module is not None and spec.loader is not None:
                    spec.loader.exec_module(module)
                    
                    # 查找第一个文件类型的参数
                    if hasattr(module, 'TOOL_PARAMS'):
                        for param in module.TOOL_PARAMS:
                            if param.get('type') == 'file':
                                param_name = param.get('name')
                                if hasattr(self, f'param_{param_name}'):
                                    var = getattr(self, f'param_{param_name}')
                                    if hasattr(var, 'set'):
                                        var.set(file_path)
                                        break
        except Exception as e:
            print(f"填充文件参数失败: {e}")

    def add_tool(self, file_path):
        """添加工具"""
        tool_name = Path(file_path).stem
        if tool_name in self.tools:
            messagebox.showwarning("警告", "该工具已存在")
            return
        
        try:
            # 尝试导入模块以验证
            spec = importlib.util.spec_from_file_location(tool_name, file_path)
            if spec is not None:
                module = importlib.util.module_from_spec(spec)
                if module is not None and spec.loader is not None:
                    spec.loader.exec_module(module)
                    
                    # 复制文件到tools目录
                    tools_dir = Path("tools")
                    if not tools_dir.exists():
                        tools_dir.mkdir()
                    target_path = tools_dir / Path(file_path).name
                    if module.__file__ is not None:
                        target_path.write_text(module.__file__)
                    
                    # 刷新工具列表
                    self.load_tools()
                    messagebox.showinfo("成功", "工具已添加")
                else:
                    messagebox.showerror("错误", "无法导入模块")
            else:
                messagebox.showerror("错误", "无法导入模块")
        except Exception as e:
            messagebox.showerror("错误", f"添加工具时出错: {str(e)}")

def main():
    if DND_SUPPORTED:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()  # 使用支持拖拽的Tk
    else:
        root = tk.Tk()
    app = ToolFramework(root)
    root.mainloop()

if __name__ == "__main__":
    main()