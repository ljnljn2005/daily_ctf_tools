import sys
from gmpy2 import *
import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
from ctypes import windll
import traceback
import logging
from factordb.factordb import FactorDB
import RSAjudge
import math
from Crypto.Util.number import *
import threading
import libnum
# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='rsa_tool.log'
)


class OutputRedirector:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, text):
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.insert(tk.END, text)
        self.text_widget.see(tk.END)
        self.text_widget.config(state=tk.DISABLED)

    def flush(self):
        pass


# 将worker函数移到类外部，使其可被pickle
def judge_worker(data):
    """独立的worker函数，用于多进程执行"""
    try:
        result = RSAjudge.judge(data)
        return (True, result)
    except Exception as e:
        return (False, str(e))


class RSAApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CTF RSA 解题工具 v1.0")

        # 设置DPI感知（适配高分辨率屏幕）
        self.set_dpi_aware()

        # 初始化界面
        self.create_widgets()

        # 初始化数据
        self.RSAdata = {}

        # 重定向标准输出
        self.redirect_output()

        # 初始化RSAjudge
        self.init_rsa_judge()

    def set_dpi_aware(self):
        try:
            windll.shcore.SetProcessDpiAwareness(1)
            self.root.tk.call('tk', 'scaling', 1.5)
        except:
            pass

    def redirect_output(self):
        sys.stdout = OutputRedirector(self.output_text)
        sys.stderr = OutputRedirector(self.output_text)

    def init_rsa_judge(self):
        """初始化RSAjudge模块，防止其直接退出程序"""
        if hasattr(RSAjudge, 'exit'):
            RSAjudge.exit = lambda code=0: None

    def create_widgets(self):
        # 主框架
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # 创建菜单栏
        self.create_menu()

        # 主内容框架（左侧内容+右侧按钮）
        content_frame = tk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧内容框架（参数输入+分析结果）
        left_frame = tk.Frame(content_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 数据编辑框
        editor_frame = tk.LabelFrame(left_frame, text="参数输入", padx=5, pady=5)
        editor_frame.pack(fill=tk.BOTH, expand=True)

        self.data_editor = scrolledtext.ScrolledText(
            editor_frame,
            width=80,
            height=15,
            font=('Consolas', 10),
            wrap=tk.WORD
        )
        self.data_editor.pack(fill=tk.BOTH, expand=True)

        # 输出框
        output_frame = tk.LabelFrame(left_frame, text="分析结果", padx=5, pady=5)
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            width=80,
            height=15,
            font=('Consolas', 10),
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # 右侧框架（包含小工具框架和运行按钮）
        right_frame = tk.Frame(content_frame, width=250)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_frame.pack_propagate(False)

        # 小工具容器框架
        tools_container = tk.Frame(right_frame)
        tools_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # ========== 素数分解类 ==========
        factor_frame = tk.LabelFrame(tools_container, text="素数分解", padx=5, pady=5)
        factor_frame.pack(fill=tk.X, pady=(0, 10))

        # FactorDB查询按钮
        factordb_btn = tk.Button(factor_frame, text="查询FactorDB", command=self.query_factordb, width=15)
        factordb_btn.pack(pady=3, fill=tk.X)

        # NextPrime分解按钮
        nextprime_btn = tk.Button(factor_frame, text="NextPrime分解", command=self.try_nextprime, width=15)
        nextprime_btn.pack(pady=3, fill=tk.X)

        # 共享素数按钮
        sharedprime_btn = tk.Button(factor_frame, text="共享素数分解", command=self.try_shared_prime, width=15)
        sharedprime_btn.pack(pady=3, fill=tk.X)

        # 三素数pqr分解按钮
        three_primes_btn = tk.Button(factor_frame, text="三素数pqr分解", command=self.try_three_primes, width=15)
        three_primes_btn.pack(pady=3, fill=tk.X)

        # n=p^3*q变式按钮
        p3q_btn = tk.Button(factor_frame, text="n=p³*q变式", command=self.try_p3q, width=15)
        p3q_btn.pack(pady=3, fill=tk.X)

        # ========== 加密指数类 ==========
        exponent_frame = tk.LabelFrame(tools_container, text="加密指数", padx=5, pady=5)
        exponent_frame.pack(fill=tk.X, pady=(0, 10))

        # e和phi不互素按钮
        e_phi_not_coprime_btn = tk.Button(exponent_frame, text="e和phi不互素", command=self.try_e_phi_not_coprime, width=15)
        e_phi_not_coprime_btn.pack(pady=3, fill=tk.X)

        # 低加密指数攻击按钮
        try_low_jiami_attack_btn = tk.Button(exponent_frame, text="低加密指数攻击", command=self.try_low_jiami_zhishu_attack, width=15)
        try_low_jiami_attack_btn.pack(pady=3, fill=tk.X)

        # 低加密指数攻击（列表）按钮
        try_low_jiami_attack_list_btn = tk.Button(exponent_frame, text="低加密指数攻击（列表）", command=self.try_low_jiami_zhishu_attack_list, width=15)
        try_low_jiami_attack_list_btn.pack(pady=3, fill=tk.X)

        # e=2按钮
        e_equals_2_btn = tk.Button(exponent_frame, text="e=2 (Rabin)", command=self.try_e_equals_2, width=15)
        e_equals_2_btn.pack(pady=3, fill=tk.X)

        # ========== 其他攻击类 ==========
        attack_frame = tk.LabelFrame(tools_container, text="其他攻击", padx=5, pady=5)
        attack_frame.pack(fill=tk.X, pady=(0, 10))

        # 小明文攻击按钮
        small_root_btn = tk.Button(attack_frame, text="小明文攻击", command=self.try_small_root, width=15)
        small_root_btn.pack(pady=3, fill=tk.X)

        # 共模攻击按钮
        gongmo_btn = tk.Button(attack_frame, text="共模攻击", command=self.gongmo_attack, width=15)
        gongmo_btn.pack(pady=3, fill=tk.X)

        # 运行按钮（单独放在右下角）
        run_btn = tk.Button(right_frame, text="一把梭解析", command=self.safe_run_analysis, width=15, height=2)
        run_btn.pack(side=tk.BOTTOM, pady=(10, 0), fill=tk.X)

        # 加载默认数据
        self.load_default_data()

    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="加载文件", command=self.load_file)
        file_menu.add_command(label="保存文件", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=file_menu)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="帮助", command=self.show_help)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.root.config(menu=menubar)

    def load_default_data(self):
        try:
            with open("data.txt", "r", encoding='utf-8') as f:
                content = f.read()
                self.data_editor.delete(1.0, tk.END)
                self.data_editor.insert(tk.END, content)
        except FileNotFoundError:
            default_data = """n=123456789
e=65537
c=12345678"""
            self.data_editor.insert(tk.END, default_data)

    def load_file(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="选择参数文件"
        )
        if filepath:
            try:
                with open(filepath, "r", encoding='utf-8') as f:
                    content = f.read()
                    self.data_editor.delete(1.0, tk.END)
                    self.data_editor.insert(tk.END, content)
                print(f"已加载文件: {filepath}")
            except Exception as e:
                messagebox.showerror("错误", f"加载文件失败: {str(e)}")

    def save_file(self):
        content = self.data_editor.get(1.0, tk.END)
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="保存参数文件"
        )
        if filepath:
            try:
                with open(filepath, "w", encoding='utf-8') as f:
                    f.write(content)
                print(f"已保存文件: {filepath}")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件失败: {str(e)}")

    def query_factordb(self):
        """使用factordb-pcli库查询分解结果"""
        try:
            # 获取当前n值
            content = self.data_editor.get(1.0, tk.END)
            n = None

            # 查找n值
            for line in content.split('\n'):
                line = line.strip().replace(" ", "")
                if line.lower().startswith('n='):
                    n_str = line[2:]
                    try:
                        n = int(n_str)
                        break
                    except:
                        continue

            if n is None:
                messagebox.showwarning("警告", "未找到有效的n值")
                return

            print(f"正在查询FactorDB: n={n}")

            # 使用factordb-pcli库查询
            f = FactorDB(n)
            f.connect()

            if f.get_status() == 'FF':  # 完全分解
                factors = f.get_factor_list()

                if len(factors) >= 2:
                    p, q = factors[0], factors[1]
                    print(f"分解结果: p={p}, q={q}")

                    # 更新编辑器内容
                    new_lines = []
                    for line in content.split('\n'):
                        line = line.strip()
                        if not line.lower().startswith('p=') and not line.lower().startswith('q='):
                            new_lines.append(line)

                    # 添加新的p和q
                    new_lines.append(f"p={p}")
                    new_lines.append(f"q={q}")

                    # 更新编辑器
                    self.data_editor.delete(1.0, tk.END)
                    self.data_editor.insert(tk.END, "\n".join(new_lines))

                    # 自动保存到data.txt
                    with open("data.txt", "w", encoding='utf-8') as f:
                        f.write("\n".join(new_lines))

                    print("已自动更新p和q的值并保存到data.txt")
                else:
                    print("警告: 获取的因数不足2个")
            else:
                print(f"警告: 因数分解状态为 {f.get_status()}，不是完全分解")

        except Exception as e:
            print(f"查询FactorDB失败: {str(e)}")
            print(traceback.format_exc())

    def try_nextprime(self):
        """尝试使用next_prime方法分解n"""
        try:
            # 获取当前n值
            content = self.data_editor.get(1.0, tk.END)
            n = None

            # 查找n值
            for line in content.split('\n'):
                line = line.strip().replace(" ", "")
                if line.lower().startswith('n='):
                    n_str = line[2:]
                    try:
                        n = int(n_str)
                        break
                    except:
                        continue

            if n is None:
                messagebox.showwarning("警告", "未找到有效的n值")
                return

            print(f"尝试使用next_prime方法分解n={n}")

            # 计算平方根
            sn = isqrt(n)
            print(f"n的平方根: {sn}")

            # 寻找下一个素数
            q = gmpy2.next_prime(sn)
            print(f"下一个素数: {q}")

            # 计算p
            p = n // q

            # 验证
            if p * q == n and gmpy2.is_prime(p) and gmpy2.is_prime(q):
                print("分解成功!")
                print(f"p={p}")
                print(f"q={q}")

                # 更新编辑器内容
                new_lines = []
                for line in content.split('\n'):
                    line = line.strip()
                    if not line.lower().startswith('p=') and not line.lower().startswith('q='):
                        new_lines.append(line)

                # 添加新的p和q
                new_lines.append(f"p={p}")
                new_lines.append(f"q={q}")

                # 更新编辑器
                self.data_editor.delete(1.0, tk.END)
                self.data_editor.insert(tk.END, "\n".join(new_lines))

                # 自动保存到data.txt
                with open("data.txt", "w", encoding='utf-8') as f:
                    f.write("\n".join(new_lines))

                print("已自动更新p和q的值并保存到data.txt")
            else:
                print("分解失败: p*q != n 或 p/q不是素数")
                print(f"验证: p*q = {p*q} (n={n})")
                print(f"p是素数: {gmpy2.is_prime(p)}")
                print(f"q是素数: {gmpy2.is_prime(q)}")
                print("继续尝试费马分解：")
                a = isqrt(n)
                b2 = a * a - n
                b = isqrt(n)
                count = 0
                while b * b != b2:
                    a = a + 1
                    b2 = a * a - n
                    b = isqrt(b2)
                    count += 1
                p = a + b
                q = a - b
                if p * q == n and gmpy2.is_prime(p) and gmpy2.is_prime(q):
                    print("分解成功!")
                    print(f"p={p}")
                    print(f"q={q}")

                    # 更新编辑器内容
                    new_lines = []
                    for line in content.split('\n'):
                        line = line.strip()
                        if not line.lower().startswith('p=') and not line.lower().startswith('q='):
                            new_lines.append(line)

                    # 添加新的p和q
                    new_lines.append(f"p={p}")
                    new_lines.append(f"q={q}")

                    # 更新编辑器
                    self.data_editor.delete(1.0, tk.END)
                    self.data_editor.insert(tk.END, "\n".join(new_lines))

                    # 自动保存到data.txt
                    with open("data.txt", "w", encoding='utf-8') as f:
                        f.write("\n".join(new_lines))

                    print("已自动更新p和q的值并保存到data.txt")
                else:
                    print("分解失败: p*q != n 或 p/q不是素数")
                    print(f"验证: p*q = {p * q} (n={n})")
                    print(f"p是素数: {gmpy2.is_prime(p)}")
                    print(f"q是素数: {gmpy2.is_prime(q)}")


        except Exception as e:
            print(f"next_prime分解失败: {str(e)}")
            print(traceback.format_exc())

    def try_shared_prime(self):
        """尝试使用共享素数方法分解n1和n2"""
        try:
            # 获取当前数据
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)

            # 检查必要参数
            if 'n1' not in data or 'n2' not in data:
                print("缺少n1或n2参数")
                return

            n1 = data['n1']
            n2 = data['n2']

            # 计算最大公约数
            q = gmpy2.gcd(n1, n2)
            print(f"找到共享素数 q = {q}")

            if q == 1:
                print("未找到共享素数")
                return

            # 计算p1和p2
            p1 = n1 // q
            p2 = n2 // q

            # 验证
            if p1 * q == n1 and p2 * q == n2:
                print("分解成功!")
                print(f"对于n1: p1 = {p1}, q = {q}")
                print(f"对于n2: p2 = {p2}, q = {q}")

                # 如果提供了e和c，尝试解密
                if 'e' in data and 'c' in data:
                    e = data['e']
                    c1 = data['c']

                    phi = (p1 - 1) * (q - 1)
                    try:
                        d1 = gmpy2.invert(e, (q - 1) * (p1 - 1))
                        d2 = gmpy2.invert(e, (q - 1) * (p2 - 1))
                        # 按照题目加密顺序反向解密
                        c = 60406168302768860804211220055708551816238816061772464557956985699400782163597251861675967909246187833328847989530950308053492202064477410641014045601986036822451416365957817685047102703301347664879870026582087365822433436251615243854347490600004857861059245403674349457345319269266645006969222744554974358264
                        m = pow(c, d2, n2)
                        m = pow(m, d1, n1)
                        print(f"解密结果: m = {m}")
                        print(f"ASCII解码: {long_to_bytes(int(m))}")
                    except Exception as e:
                        print(f"解密过程中出错: {str(e)}")
                if 'e' in data and 'c1' in data:
                    e = data['e']
                    c1 = data['c1']

                    phi = (p1 - 1) * (q - 1)
                    try:
                        d = gmpy2.invert(e, phi)  # 使用gmpy2的invert函数
                        m = gmpy2.powmod(c1, d, n1)
                        print(f"解密结果: m = {m}")
                        print(f"ASCII解码: {long_to_bytes(int(m))}")
                    except Exception as e:
                        print(f"解密过程中出错: {str(e)}")
                # 更新编辑器内容
                new_lines = []
                for line in content.split('\n'):
                    line = line.strip()
                    if not line.lower().startswith('p1=') and not line.lower().startswith(
                            'p2=') and not line.lower().startswith('q='):
                        new_lines.append(line)

                # 添加新的p1, p2和q
                new_lines.append(f"p1={p1}")
                new_lines.append(f"p2={p2}")
                new_lines.append(f"q={q}")

                # 更新编辑器
                self.data_editor.delete(1.0, tk.END)
                self.data_editor.insert(tk.END, "\n".join(new_lines))

                # 自动保存到data.txt
                with open("data.txt", "w", encoding='utf-8') as f:
                    f.write("\n".join(new_lines))

                print("已自动更新p1, p2和q的值并保存到data.txt")
            else:
                print("分解失败: p1*q != n1 或 p2*q != n2")
        except Exception as e:
            print(f"共享素数分解失败: {str(e)}")
            print(traceback.format_exc())

    def try_three_primes(self):
        """尝试分解n=p*q*r的情况"""
        try:
            # 获取当前数据
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)
            try:
                n = data['n']
            except KeyError:
                print("未提供n")
            e = data['e']
            c = data['c']

            # 检查是否已经有三个素数因子
            primes = []
            if 'p' in data:
                primes.append(data['p'])
            if 'q' in data:
                primes.append(data['q'])
            if 'r' in data:
                primes.append(data['r'])
            have_n=True
            if len(primes) == 3:
                print("已提供三个素数因子，直接进行解密...")
                p, q, r = primes[0], primes[1], primes[2]
                have_n = False
            else:
                print("尝试分解n=p*q*r...")

                # 尝试从FactorDB获取分解
                f = FactorDB(n)
                f.connect()

                if f.get_status() == 'FF':  # 完全分解
                    factors = f.get_factor_list()

                    if len(factors) >= 3:
                        p, q, r = factors[0], factors[1], factors[2]
                        print(f"分解结果: p={p}, q={q}, r={r}")
                    else:
                        print("警告: 获取的因数不足3个")
                        return
                else:
                    print(f"警告: 因数分解状态为 {f.get_status()}，不是完全分解")
                    return

            # 验证分解
            if not have_n:
                n = p * q * r
            if p * q * r == n and gmpy2.is_prime(p) and gmpy2.is_prime(q) and gmpy2.is_prime(r):
                print("分解验证成功!")
                print(f"p = {p}")
                print(f"q = {q}")
                print(f"r = {r}")

                # 计算phi和d
                bigphi = (p - 1) * (q - 1) * (r - 1)
                smallphi=(p-1)*(q-1)
                try:
                    d = gmpy2.invert(e, bigphi)
                    m = gmpy2.powmod(c, d, n)
                    print(f"解密结果: m = {m}")
                    print(f"ASCII解码: {long_to_bytes(int(m))}")
                    # 更新编辑器内容
                    new_lines = []
                    for line in content.split('\n'):
                        line = line.strip()
                        if not line.lower().startswith('p=') and not line.lower().startswith(
                                'q=') and not line.lower().startswith('r='):
                            new_lines.append(line)

                    # 添加新的p、q和r
                    new_lines.append(f"p={p}")
                    new_lines.append(f"q={q}")
                    new_lines.append(f"r={r}")

                    # 更新编辑器
                    self.data_editor.delete(1.0, tk.END)
                    self.data_editor.insert(tk.END, "\n".join(new_lines))

                    # 自动保存到data.txt
                    with open("data.txt", "w", encoding='utf-8') as f:
                        f.write("\n".join(new_lines))

                    print("已自动更新p、q和r的值并保存到data.txt")
                except ZeroDivisionError:
                    print("解密过程中出现ZeroDivisionError，尝试使用小phi进行解密...")
                    smalld = gmpy2.invert(e, smallphi)
                    try:
                        smallm = gmpy2.powmod(c, smalld, p * q)
                        print(f"解密结果: m = {smallm}")
                        print(f"ASCII解码: {long_to_bytes(int(smallm))}")
                    except Exception as e:
                        print(f"解密过程中出错: {str(e)}")
            else:
                print("分解验证失败: p*q*r != n 或 p/q/r不是素数")
                print(f"验证: p*q*r = {p * q * r} (n={n})")
                print(f"p是素数: {gmpy2.is_prime(p)}")
                print(f"q是素数: {gmpy2.is_prime(q)}")
                print(f"r是素数: {gmpy2.is_prime(r)}")

        except Exception as e:
            print(f"三素数分解失败: {str(e)}")
            print(traceback.format_exc())
    def try_p3q(self):
        content = self.data_editor.get(1.0, tk.END)
        data = self.parse_data(content)
        p=data['p']
        q=data['q']
        e=data['e']
        c=data['c']
        try:
            n = data['n']
        except KeyError:
            n = (p ** 3) * q
        phi = (p ** 2) * (p - 1) * (q - 1)
        d = inverse(e, phi)
        m = gmpy2.powmod(c, d, n)
        print(f"解密结果: m = {m}")
        print(f"ASCII解码: {long_to_bytes(int(m))}")

    def try_e_phi_not_coprime(self):
        """处理e和phi不互素的情况"""
        try:
            # 获取当前数据
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)

            # 检查必要参数
            required_params = ['e', 'c']

            if not all(k in data for k in required_params):
                print("缺少必要参数，需要e和c")
                return
            if 'n' not in data:
                n=data['p']*data['q']
            else:
                n = data['n']
            e = data['e']
            c = data['c']

            # 检查是否已有分解
            if 'p' in data and 'q' in data:
                p = data['p']
                q = data['q']
                print("使用已有的p和q计算phi...")
            elif 'phi' in data:
                phi = data['phi']
                print("使用已有的phi值...")
            else:
                print("请先分解n或提供phi值")
                return

            # 如果没有phi，计算phi
            if 'phi' not in data:
                phi = (p - 1) * (q - 1)

            # 计算gcd(e, phi)
            g = gmpy2.gcd(e, phi)
            print(f"gcd(e, phi) = {g}")

            if g == 1:
                print("e和phi互素，无需使用此工具")
                return

            # 计算phi' = phi / g
            phi_prime = phi // g
            print(f"phi' = phi / {g} = {phi_prime}")

            # 计算d' = e^-1 mod phi'
            try:
                d_prime = gmpy2.invert(e, phi_prime)
                print(f"d' = e^-1 mod phi' = {d_prime}")
            except:
                print("无法计算d'，e和phi'不互素")
                print("尝试e=131074")
                try:
                    phi = (p - 1) * (q - 1)
                    d = gmpy2.invert(e // 2, phi)
                    m = gmpy2.powmod(c, d, p * q)
                    print("成功，m的值为",long_to_bytes(isqrt(m)))
                except Exception as e:
                    print(f"e=131074时出错: {str(e)}")
                return

            # 计算m' = c^d' mod n
            m_prime = gmpy2.powmod(c, d_prime, n)
            print(f"m' = c^d' mod n = {m_prime}")

            # 尝试找到m使得 m^e ≡ c mod n
            print("尝试寻找m使得 m^e ≡ c mod n...")

            # 计算k次根，其中k = g
            # 使用Adleman-Manders-Miller算法计算k次根
            def kth_root(a, k, p):
                """计算a mod p的k次根"""
                if a == 0:
                    return 0
                if k == 0:
                    return 1
                phi_p = p - 1
                assert gmpy2.gcd(k, phi_p) == 1
                u = gmpy2.invert(k, phi_p)
                return gmpy2.powmod(a, u, p)

            # 分解n为p和q（如果已知）
            if 'p' in data and 'q' in data:
                p = data['p']
                q = data['q']

                # 计算m_p和m_q
                try:
                    m_p = kth_root(m_prime % p, g, p)
                    m_q = kth_root(m_prime % q, g, q)

                    # 使用中国剩余定理组合结果
                    def crt(a1, a2, n1, n2):
                        """中国剩余定理"""
                        g, x, y = gmpy2.gcdext(n1, n2)
                        assert g == 1
                        return (a1 * n2 * y + a2 * n1 * x) % (n1 * n2)

                    m = crt(m_p, m_q, p, q)
                    print(f"找到可能的m: {m}")
                    print(f"ASCII解码: {long_to_bytes(int(m))}")

                    # 验证
                    if gmpy2.powmod(m, e, n) == c:
                        print("验证成功: m^e ≡ c mod n")
                    else:
                        print("验证失败: m^e ≠ c mod n")

                    # 可能有多个解
                    print("可能有多个解，尝试其他根...")
                    roots_p = []
                    roots_q = []

                    # 找到p的所有g次根
                    def find_roots(a, k, p):
                        """找到a mod p的所有k次根"""
                        if a == 0:
                            return [0]
                        g = gmpy2.powmod(a, (p - 1) // k, p)
                        if g != 1:
                            return []
                        primitive_root = 2
                        while True:
                            if gmpy2.powmod(primitive_root, (p - 1), p) == 1:
                                break
                            primitive_root += 1
                        t = 0
                        while gmpy2.powmod(primitive_root, t, p) != a:
                            t += 1
                        roots = []
                        for i in range(k):
                            root = gmpy2.powmod(primitive_root, (t + i * (p - 1) // k) % (p - 1), p)
                            roots.append(root)
                        return roots

                    roots_p = find_roots(m_prime % p, g, p)
                    roots_q = find_roots(m_prime % q, g, q)

                    print(f"在模p下有 {len(roots_p)} 个解")
                    print(f"在模q下有 {len(roots_q)} 个解")

                    # 组合所有可能的解
                    solutions = []
                    for rp in roots_p:
                        for rq in roots_q:
                            m_candidate = crt(rp, rq, p, q)
                            if gmpy2.powmod(m_candidate, e, n) == c:
                                solutions.append(m_candidate)

                    print(f"找到 {len(solutions)} 个有效解:")
                    for i, sol in enumerate(solutions):
                        print(f"解{i + 1}: {sol}")
                        print(f"ASCII解码: {long_to_bytes(int(sol))}")

                except Exception as e:
                    print(f"计算k次根时出错: {str(e)}")
            else:
                print("需要n的分解(p和q)来计算所有可能的解")

        except Exception as e:
            print(f"e和phi不互素计算失败: {str(e)}")
            print(traceback.format_exc())
    def try_small_root(self):
        try:
            # 获取当前数据
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)
            # 检查必要参数
            required_params = ['e', 'c']
            if not all(k in data for k in required_params):
                print("缺少必要参数，需要e和c")
                return
            e=data['e']
            c=data['c']
            m = gmpy2.iroot(c, e)

            print("小明文攻击解析结果：",long_to_bytes(m[0]))
        except Exception as e:
            print(f"e和phi不互素计算失败: {str(e)}")
            print(traceback.format_exc())
    def try_low_jiami_zhishu_attack(self):
        try:
            # 获取当前数据
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)
            # 检查必要参数
            required_params = ['e', 'c','n']
            if not all(k in data for k in required_params):
                print("缺少必要参数，需要e、n和c")
                return
            e=data['e']
            c=data['c']
            n=data['n']
            for k in range(100000):
                print("正在尝试：",k)
                cc = c + k * n
                res = gmpy2.iroot(cc, e)
                if res[1]:
                    m = res[0]
                    print("*" * 30)
                    print("找到m：", long_to_bytes(m))
                    print('k:', k)  # 11
                    break
        except Exception as e:
            print(f"e和phi不互素计算失败: {str(e)}")
            print(traceback.format_exc())

    def try_low_jiami_zhishu_attack_list(self):
        try:
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)

            # 检查必要参数
            required_params = ['e', 'c_list', 'n_list']
            if not all(k in data for k in required_params):
                missing = [k for k in required_params if k not in data]
                print(f"缺少必要参数: {', '.join(missing)}")
                return

            e = data['e']
            c_list = data['c_list']
            n_list = data['n_list']

            # 检查列表长度是否一致
            if len(c_list) != len(n_list):
                print(f"错误: c_list长度({len(c_list)})与n_list长度({len(n_list)})不一致")
                return

            # 检查是否至少有两个密文
            if len(c_list) < 2:
                print("警告: 需要至少两个密文和模数进行攻击")
                return

            print(f"正在执行低加密指数攻击(列表模式) e={e}")
            print(f"共有 {len(c_list)} 组密文/模数")

            # 计算公共模数积
            N = 1
            for n in n_list:
                N *= n

            M_list = []
            for n in n_list:
                M_list.append(N // n)

            t_list = []
            for i in range(len(n_list)):
                try:
                    t_list.append(gmpy2.invert(M_list[i], n_list[i]))
                except Exception as e:
                    print(f"错误: 无法计算模逆元，位置 {i + 1}/{len(n_list)}")
                    print(f"详情: {str(e)}")
                    return

            summary = 0
            for i in range(len(n_list)):
                summary = (summary + c_list[i] * t_list[i] * M_list[i]) % N

            try:
                m = gmpy2.iroot(summary, e)[0]
                result = libnum.n2s(int(m))
                print("\n" + "=" * 40)
                print("攻击成功! 解密结果:")
                print(result.decode())
                print("=" * 40)

                # 在输出中格式化显示结果
                hex_str = result.hex()
                hex_formatted = ' '.join([hex_str[i:i + 2] for i in range(0, len(hex_str), 2)])

                print("\n十六进制格式:")
                print(hex_formatted)

                print("\n原始字节:")
                print(result)
            except Exception as e:
                print(f"错误: 无法计算e次根 {e}")

        except Exception as e:
            print(f"低加密指数攻击(列表)失败: {str(e)}")
            print(traceback.format_exc())
    def try_e_equals_2(self):
        try:
            # 获取当前数据
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)
            required_params = ['p','q','e', 'c']
            if not all(k in data for k in required_params):
                print("缺少必要参数，需要p、q、e和c")
                return
            p=data['p']
            q=data['q']
            e=data['e']
            c=data['c']

            def rabin_attack(c, n, p, q):
                c1 = powmod(c, (p + 1) // 4, p)
                c2 = powmod(c, (q + 1) // 4, q)
                cp1 = p - c1
                cp2 = q - c2

                t1 = invert(p, q)
                t2 = invert(q, p)

                m1 = (q * c1 * c2 + p * c2 * t1) % n
                m2 = (q * c1 * t2 + p * cp2 * t1) % n
                m3 = (q * cp1 * t2 + p * c2 * t1) % n
                m4 = (q * cp1 * t2 + p * cp2 * t1) % n

                return m1, m2, m3, m4

            ms = rabin_attack(c, p * q, p, q)

            for m in ms:
                print("获得可能的答案：",long_to_bytes(m))
        except Exception as e:
            print(f"e和phi不互素计算失败: {str(e)}")

    def gongmo_attack(self):
        try:
            content = self.data_editor.get(1.0, tk.END)
            data = self.parse_data(content)
            required_params = ['e', 'c1', 'c2','n']
            if not all(k in data for k in required_params):
                print("缺少必要参数，需要e、c1、c2、n")
                return
            n = data['n']
            c2 = data['c2']
            e1e2 = data['e']
            c1 = data['c1']
            def rsa_gong_N_def(e1, e2, c1, c2, n):  # 共模攻击函数
                e1, e2, c1, c2, n = int(e1), int(e2), int(c1), int(c2), int(n)
                print("e1,e2:", e1, e2)
                s = gmpy2.gcdext(e1,
                                 e2)  ##`gmpy2.gcdext(e1, e2)` 是 `gmpy2` 库中的一个函数，用于计算两个整数 e1 和 e2 的最大公约数及其系数。具体来说，`gmpy2.gcdext(e1, e2)` 返回一个三元组 `(gcd, s, t)`，其中 `gcd` 是 e1 和 e2 的最大公约数，`s` 和 `t` 是满足 `s * e1 + t * e2 = gcd` 的整数。

                ##在共模攻击算法中，需要使用 `gmpy2.gcdext` 函数求解 e1 和 e2 的最大公约数及其系数，以便计算解密密钥。
                print("mpz:", s)
                s1 = s[1]
                s2 = s[2]
                if s1 < 0:
                    s1 = - s1
                    c1 = gmpy2.invert(c1,
                                      n)  # 在共模攻击算法中，当 s1 或 s2 为负数时，需要对相应的密文取模逆元，以保证计算正确。因此，可以使用 gmpy2.invert 函数计算密文 c1 或 c2 在模 n 意义下的乘法逆元，以便进行计算。
                    print("c1=", c1)
                elif s2 < 0:
                    s2 = - s2
                    c2 = gmpy2.invert(c2, n)
                    print("c2=", c2)
                m = (pow(c1, s1, n) * pow(c2, s2, n)) % n
                return int(m)

            def de(c, e, n):  # 因为此时的m不是真正的m，而是m^k，所以对m^k进行爆破
                k = 0
                while k < 1000:  # 指定k小于1000
                    mk = c + n * k
                    flag, true1 = gmpy2.iroot(mk, e)  # 返回的第一个数值为开方数，第二个数值为布尔型，可整除为true，可自行测试
                    if True == true1:
                        # print(libnum.n2s(int(flag)))
                        return flag
                    k += 1

            for e1 in range(2, e1e2):
                if e1e2 % e1 == 0:  # 爆破可整除的e
                    e2 = e1e2 // e1
                    c = rsa_gong_N_def(e1, e2, c1, c2, n)
                    e = gmpy2.gcd(e1, e2)
                    m1 = de(c, e, n)
                    if m1:  # 指定输出m1
                        print(libnum.n2s(int(m1)))

        except Exception as e:
            print(f"e和phi不互素计算失败: {str(e)}")

    def safe_run_analysis(self):
        """安全执行分析，捕获所有异常"""
        try:
            self.run_analysis()
        except SystemExit:
            print("警告: 检测到程序退出请求，已阻止")
        except Exception as e:
            error_msg = f"严重错误: {str(e)}\n{traceback.format_exc()}"
            print(error_msg)
            messagebox.showerror("运行时错误", error_msg)
        finally:
            # 确保窗口不会意外关闭
            self.root.update()

    def run_analysis(self):
        # 清空输出
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)

        # 获取编辑框内容
        content = self.data_editor.get(1.0, tk.END)

        # 保存到临时文件
        try:
            with open("data.txt", "w", encoding='utf-8') as f:
                f.write(content)
            print("-----输入数据-----")
            print(content)
        except Exception as e:
            messagebox.showerror("错误", f"保存临时文件失败: {str(e)}")
            return

        # 解析数据
        try:
            self.RSAdata = self.parse_data(content)
        except Exception as e:
            print(f"参数解析错误: {str(e)}")
            return

        # 使用线程执行分析
        def worker():
            try:
                result = RSAjudge.judge(self.RSAdata)
                print(result)
            except Exception as e:
                print(f"分析过程中出错: {str(e)}")
                print(traceback.format_exc())

        # 启动线程
        analysis_thread = threading.Thread(target=worker)
        analysis_thread.daemon = True  # 设置为守护线程，主程序退出时会自动结束
        analysis_thread.start()

    def validate_data(self, data):
        """验证必要参数是否存在"""
        required = ['n', 'e', 'c']
        return all(k in data for k in required)

    def parse_data(self, content):
        RSAdata = {}
        lines = content.split('\n')

        for line in lines:
            line = line.strip().replace(" ", "")
            if not line:
                continue

            if "n=" in line.lower() and "n1" not in line.lower() and "n2" not in line.lower():
                n = gmpy2.mpz(line[2:])
                RSAdata['n'] = n
            elif "p=" in line.lower() and "dp" not in line.lower():
                p = gmpy2.mpz(line[2:])
                RSAdata['p'] = p
            elif "q=" in line.lower() and "dq" not in line.lower():
                q = gmpy2.mpz(line[2:])
                RSAdata['q'] = q
            elif "e=" in line.lower() and "e1" not in line.lower() and "e2" not in line.lower():
                e = gmpy2.mpz(line[2:])
                RSAdata['e'] = e
            elif "c=" in line.lower() and "c1" not in line.lower() and "c2" not in line.lower():
                c = gmpy2.mpz(line[2:])
                RSAdata['c'] = c
            elif "r=" in line.lower():
                r = gmpy2.mpz(line[2:])
                RSAdata['r'] = r
            elif "m=" in line.lower():
                m = gmpy2.mpz(line[2:])
                RSAdata['m'] = m
            elif "d=" in line.lower():
                d = gmpy2.mpz(line[2:])
                RSAdata['d'] = d
            elif "dp=" in line.lower():
                dp = gmpy2.mpz(line[3:])
                RSAdata['dp'] = dp
            elif "dq=" in line.lower():
                dq = gmpy2.mpz(line[3:])
                RSAdata['dq'] = dq
            elif "n1=" in line.lower():
                n1 = gmpy2.mpz(line[3:])
                RSAdata['n1'] = n1
            elif "n2=" in line.lower():
                n2 = gmpy2.mpz(line[3:])
                RSAdata['n2'] = n2
            elif "e1=" in line.lower():
                e1 = gmpy2.mpz(line[3:])
                RSAdata['e1'] = e1
            elif "e2=" in line.lower():
                e2 = gmpy2.mpz(line[3:])
                RSAdata['e2'] = e2
            elif "c1=" in line.lower():
                c1 = gmpy2.mpz(line[3:])
                RSAdata['c1'] = c1
            elif "c2=" in line.lower():
                c2 = gmpy2.mpz(line[3:])
                RSAdata['c2'] = c2
            elif "phi=" in line.lower():
                phi = gmpy2.mpz(line[4:])
                RSAdata['phi'] = phi
            elif "c_list=" in line.lower():
                # 处理c_list=[c1,c2,...]格式
                if '[' in line and ']' in line:
                    c_list_str = line[line.find('[') + 1:line.find(']')]
                    c_list = [gmpy2.mpz(x.strip()) for x in c_list_str.split(',') if x.strip()]
                    RSAdata['c_list'] = c_list
                # 处理多行c_list格式
                else:
                    if 'c_list' not in RSAdata:
                        RSAdata['c_list'] = []
                    c_val = gmpy2.mpz(line[7:])
                    RSAdata['c_list'].append(c_val)

            elif "n_list=" in line.lower():
                # 处理n_list=[n1,n2,...]格式
                if '[' in line and ']' in line:
                    n_list_str = line[line.find('[') + 1:line.find(']')]
                    n_list = [gmpy2.mpz(x.strip()) for x in n_list_str.split(',') if x.strip()]
                    RSAdata['n_list'] = n_list
                # 处理多行n_list格式
                else:
                    if 'n_list' not in RSAdata:
                        RSAdata['n_list'] = []
                    n_val = gmpy2.mpz(line[7:])
                    RSAdata['n_list'].append(n_val)

        return RSAdata

    def show_help(self):
        help_text = """全自动CTF RSA解题工具

功能说明：
1. 在参数输入框中输入RSA参数（n, e, c等）
2. 点击"查询FactorDB"自动分解n为p和q
3. 点击"NextPrime分解"尝试使用相邻素数分解
4. 点击"运行解析"按钮开始分析
5. 分析结果将显示在下方输出框中

依赖库：
- factordb-pcli
- gmpy2
- RSAjudge

快捷键：
Ctrl+O - 打开文件
Ctrl+S - 保存文件
F1 - 显示帮助"""
        messagebox.showinfo("帮助", help_text)
    def show_about(self):
        messagebox.showinfo("关于", "ljnljn设计开发，基于ctfrsatools")


if __name__ == '__main__':
    root = tk.Tk()
    root.geometry("1000x800+100+100")

    app = RSAApp(root)

    # 添加快捷键
    root.bind('<Control-o>', lambda e: app.load_file())
    root.bind('<Control-s>', lambda e: app.save_file())
    root.bind('<F1>', lambda e: app.show_help())

    root.mainloop()