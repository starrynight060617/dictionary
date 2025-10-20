# ui/test_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from config import get_ui_config, get_test_config
from test_manager import get_test_manager

logger = logging.getLogger(__name__)

# 动态获取配置
UI_CONFIG = get_ui_config()
TEST_CONFIG = get_test_config()

class TestUI:
    def __init__(self, parent_frame):
        """
        单词测试界面
        
        Args:
            parent_frame: 父框架
        """
        self.parent = parent_frame
        self.test_manager = get_test_manager()
        self.setup_ui()
    
    def setup_ui(self):
        """设置测试界面"""
        # 主框架
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
        
        # 测试设置区域
        self.create_test_setup_section()
        
        # 测试进行区域
        self.create_test_section()
        
        # 结果显示区域
        self.create_result_section()
        
        # 初始显示测试设置界面
        self.show_test_setup()
    
    def create_test_setup_section(self):
        """创建测试设置区域"""
        self.setup_frame = ttk.LabelFrame(self.main_frame, text="测试设置", padding="15")
        self.setup_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        self.setup_frame.columnconfigure(1, weight=1)
        
        # 单词数量输入
        ttk.Label(self.setup_frame, text="测试单词数量:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        
        self.word_count_var = tk.StringVar(value=str(TEST_CONFIG['default_words']))
        word_count_frame = ttk.Frame(self.setup_frame)
        word_count_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        self.word_count_spinbox = ttk.Spinbox(
            word_count_frame,
            from_=TEST_CONFIG['min_words'],
            to=TEST_CONFIG['max_words'],
            textvariable=self.word_count_var,
            width=10
        )
        self.word_count_spinbox.pack(side=tk.LEFT)
        
        ttk.Label(word_count_frame, text="个").pack(side=tk.LEFT, padx=(5, 0))
        
        # 开始测试按钮
        self.start_test_button = ttk.Button(
            self.setup_frame,
            text="开始测试",
            command=self.start_test
        )
        self.start_test_button.grid(row=0, column=2, padx=(10, 0), pady=5)
    
    def create_test_section(self):
        """创建测试进行区域"""
        self.test_frame = ttk.LabelFrame(self.main_frame, text="单词测试", padding="15")
        self.test_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        self.test_frame.columnconfigure(0, weight=1)
        self.test_frame.rowconfigure(1, weight=1)
        
        # 题目导航区域
        self.create_question_navigation()
        
        # 题目显示区域
        self.create_question_display()
        
        # 控制按钮区域
        self.create_control_buttons()
    
    def create_question_navigation(self):
        """创建题目导航"""
        nav_frame = ttk.Frame(self.test_frame)
        nav_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 题目进度
        self.progress_var = tk.StringVar()
        progress_label = ttk.Label(nav_frame, textvariable=self.progress_var)
        progress_label.grid(row=0, column=0, sticky=tk.W)
        
        # 分页按钮框架
        self.page_buttons_frame = ttk.Frame(nav_frame)
        self.page_buttons_frame.grid(row=0, column=1, sticky=tk.E)
    
    def create_question_display(self):
        """创建题目显示区域"""
        # 题目内容框架
        question_content_frame = ttk.Frame(self.test_frame)
        question_content_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        question_content_frame.columnconfigure(0, weight=1)
        question_content_frame.rowconfigure(1, weight=1)
        
        # 单词显示
        word_frame = ttk.Frame(question_content_frame)
        word_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(word_frame, text="单词:", font=(UI_CONFIG['font_family'], 12, 'bold')).grid(
            row=0, column=0, sticky=tk.W
        )
        
        self.word_var = tk.StringVar()
        word_label = ttk.Label(
            word_frame, 
            textvariable=self.word_var, 
            font=(UI_CONFIG['font_family'], 14, 'bold'),
            foreground='blue'
        )
        word_label.grid(row=0, column=1, sticky=tk.W, padx=(5, 0))
        
        # 音标
        self.phonetic_var = tk.StringVar()
        phonetic_label = ttk.Label(
            word_frame, 
            textvariable=self.phonetic_var,
            font=(UI_CONFIG['font_family'], 10),
            foreground='gray'
        )
        phonetic_label.grid(row=0, column=2, sticky=tk.W, padx=(10, 0))
        
        # 选项框架
        options_frame = ttk.LabelFrame(question_content_frame, text="选择正确的中文意思:")
        options_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        options_frame.columnconfigure(0, weight=1)
        
        self.option_vars = []
        self.option_buttons = []
        
        for i in range(TEST_CONFIG['choices_per_question']):
            var = tk.StringVar()
            btn = ttk.Radiobutton(
                options_frame,
                variable=tk.IntVar(value=-1),
                value=i,
                textvariable=var,
                command=lambda idx=i: self.select_option(idx)
            )
            btn.grid(row=i, column=0, sticky=tk.W, pady=5, padx=10)
            self.option_vars.append(var)
            self.option_buttons.append(btn)
        
        # 答案反馈
        self.feedback_var = tk.StringVar()
        feedback_label = ttk.Label(
            question_content_frame,
            textvariable=self.feedback_var,
            font=(UI_CONFIG['font_family'], 10)
        )
        feedback_label.grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
    
    def create_control_buttons(self):
        """创建控制按钮"""
        control_frame = ttk.Frame(self.test_frame)
        control_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 上一题按钮
        self.prev_button = ttk.Button(
            control_frame,
            text="上一题",
            command=self.previous_question
        )
        self.prev_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 下一题按钮
        self.next_button = ttk.Button(
            control_frame,
            text="下一题",
            command=self.next_question
        )
        self.next_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 提交测试按钮
        self.submit_button = ttk.Button(
            control_frame,
            text="提交测试",
            command=self.submit_test
        )
        self.submit_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 重新开始按钮
        self.restart_button = ttk.Button(
            control_frame,
            text="重新开始",
            command=self.show_test_setup
        )
        self.restart_button.pack(side=tk.LEFT)
    
    def create_result_section(self):
        """创建结果显示区域"""
        self.result_frame = ttk.LabelFrame(self.main_frame, text="测试结果", padding="15")
        self.result_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.result_frame.columnconfigure(0, weight=1)
        self.result_frame.rowconfigure(1, weight=1)
        
        # 结果统计
        result_stats_frame = ttk.Frame(self.result_frame)
        result_stats_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.result_var = tk.StringVar()
        result_label = ttk.Label(
            result_stats_frame,
            textvariable=self.result_var,
            font=(UI_CONFIG['font_family'], 12, 'bold')
        )
        result_label.grid(row=0, column=0, sticky=tk.W)
        
        # 详细结果表格
        columns = ('word', 'user_answer', 'correct_answer', 'status')
        self.result_tree = ttk.Treeview(
            self.result_frame,
            columns=columns,
            show='headings',
            height=10
        )
        
        # 设置列标题
        self.result_tree.heading('word', text='单词')
        self.result_tree.heading('user_answer', text='你的答案')
        self.result_tree.heading('correct_answer', text='正确答案')
        self.result_tree.heading('status', text='状态')
        
        # 设置列宽
        self.result_tree.column('word', width=120)
        self.result_tree.column('user_answer', width=200)
        self.result_tree.column('correct_answer', width=200)
        self.result_tree.column('status', width=80)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(
            self.result_frame,
            orient=tk.VERTICAL,
            command=self.result_tree.yview
        )
        self.result_tree.configure(yscrollcommand=scrollbar.set)
        
        self.result_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # 结果操作按钮
        result_buttons_frame = ttk.Frame(self.result_frame)
        result_buttons_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(
            result_buttons_frame,
            text="重新测试",
            command=self.show_test_setup
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            result_buttons_frame,
            text="查看详情",
            command=self.show_question_detail
        ).pack(side=tk.LEFT)
    
    def show_test_setup(self):
        """显示测试设置界面"""
        self.test_frame.grid_remove()
        self.result_frame.grid_remove()
        self.setup_frame.grid()
        
        # 重置测试
        self.test_manager.reset_test()
    
    def show_test_in_progress(self):
        """显示测试进行界面"""
        self.setup_frame.grid_remove()
        self.result_frame.grid_remove()
        self.test_frame.grid()
        
        self.update_question_display()
        self.update_navigation_buttons()
    
    def show_test_result(self):
        """显示测试结果界面"""
        self.setup_frame.grid_remove()
        self.test_frame.grid_remove()
        self.result_frame.grid()
        
        self.display_test_results()
    
    def start_test(self):
        """开始测试"""
        try:
            word_count = int(self.word_count_var.get())
            if word_count < TEST_CONFIG['min_words'] or word_count > TEST_CONFIG['max_words']:
                messagebox.showwarning("输入错误", f"单词数量应在{TEST_CONFIG['min_words']}-{TEST_CONFIG['max_words']}之间")
                return
            
            test = self.test_manager.generate_test(word_count)
            if not test:
                messagebox.showerror("错误", "无法生成测试，请检查词典数据")
                return
            
            self.show_test_in_progress()
            
        except ValueError:
            messagebox.showwarning("输入错误", "请输入有效的数字")
    
    def update_question_display(self):
        """更新题目显示"""
        question = self.test_manager.get_current_question()
        if not question:
            return
        
        # 更新进度
        current_index = self.test_manager.current_question_index + 1
        total_questions = self.test_manager.current_test['word_count']
        self.progress_var.set(f"题目 {current_index}/{total_questions}")
        
        # 更新单词和音标
        self.word_var.set(question['word'])
        self.phonetic_var.set(question['phonetic'] if question['phonetic'] else '')
        
        # 更新选项
        for i, choice in enumerate(question['choices']):
            self.option_vars[i].set(f"{chr(65+i)}. {choice}")
        
        # 清除之前的选择和反馈
        for btn in self.option_buttons:
            btn.state(['!selected'])
        self.feedback_var.set("")
        
        # 如果已经回答过，显示之前的选择
        if question['user_answer'] is not None:
            self.option_buttons[question['user_answer']].state(['selected'])
            if question['is_correct'] is not None:
                if question['is_correct']:
                    self.feedback_var.set("✓ 回答正确！")
                else:
                    correct_choice = chr(65 + question['correct_index'])
                    self.feedback_var.set(f"✗ 回答错误！正确答案是: {correct_choice}")
        
        # 更新导航按钮
        self.update_navigation_buttons()
    
    def update_navigation_buttons(self):
        """更新导航按钮"""
        if not self.test_manager.current_test:
            return
        
        total_questions = self.test_manager.current_test['word_count']
        current_index = self.test_manager.current_question_index
        
        # 更新上一题/下一题按钮状态
        self.prev_button.state(['!disabled'] if current_index > 0 else ['disabled'])
        self.next_button.state(['!disabled'] if current_index < total_questions - 1 else ['disabled'])
        
        # 更新分页按钮
        for widget in self.page_buttons_frame.winfo_children():
            widget.destroy()
        
        # 如果题目数量超过10个，显示分页按钮
        if total_questions > 10:
            pages = (total_questions + 9) // 10  # 计算总页数
            
            for page in range(pages):
                start_num = page * 10 + 1
                end_num = min((page + 1) * 10, total_questions)
                
                btn = ttk.Button(
                    self.page_buttons_frame,
                    text=f"{start_num}-{end_num}",
                    command=lambda p=page: self.go_to_page(p),
                    width=6
                )
                btn.pack(side=tk.LEFT, padx=2)
                
                # 高亮当前页
                if current_index // 10 == page:
                    btn.state(['pressed'])
    
    def go_to_page(self, page):
        """跳转到指定页"""
        question_index = page * 10
        if self.test_manager.go_to_question(question_index):
            self.update_question_display()
    
    def select_option(self, option_index):
        """选择选项"""
        question = self.test_manager.get_current_question()
        if not question:
            return
        
        is_correct = self.test_manager.submit_answer(
            self.test_manager.current_question_index, 
            option_index
        )
        
        if is_correct:
            self.feedback_var.set("✓ 回答正确！")
        else:
            correct_choice = chr(65 + question['correct_index'])
            self.feedback_var.set(f"✗ 回答错误！正确答案是: {correct_choice}")
    
    def next_question(self):
        """下一题"""
        if self.test_manager.next_question():
            self.update_question_display()
    
    def previous_question(self):
        """上一题"""
        if self.test_manager.previous_question():
            self.update_question_display()
    
    def submit_test(self):
        """提交测试"""
        # 检查是否所有题目都已回答
        unanswered = [
            i + 1 for i, answer in enumerate(self.test_manager.current_test['user_answers'])
            if answer is None
        ]
        
        if unanswered:
            if not messagebox.askyesno("确认提交", f"还有 {len(unanswered)} 题未回答，确定要提交吗？"):
                return
        
        self.show_test_result()
    
    def display_test_results(self):
        """显示测试结果"""
        result = self.test_manager.get_test_result()
        if not result:
            return
        
        # 更新结果统计
        score_text = (
            f"得分: {result['score']}/{result['total_questions']} "
            f"({result['percentage']:.1f}%)"
        )
        self.result_var.set(score_text)
        
        # 清空现有数据
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        
        # 添加结果数据
        for i, question in enumerate(result['questions']):
            user_answer = "未回答"
            if question['user_answer'] is not None:
                choice_letter = chr(65 + question['user_answer'])
                user_answer = f"{choice_letter}. {question['choices'][question['user_answer']]}"
            
            correct_choice = chr(65 + question['correct_index'])
            correct_answer = f"{correct_choice}. {question['correct_translation']}"
            
            status = "正确" if question.get('is_correct', False) else "错误"
            
            self.result_tree.insert('', tk.END, values=(
                question['word'],
                user_answer,
                correct_answer,
                status
            ))
    
    def show_question_detail(self):
        """显示题目详情"""
        selection = self.result_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择一个题目查看详情")
            return
        
        item = selection[0]
        values = self.result_tree.item(item)['values']
        word = values[0]
        
        # 这里可以显示单词的详细信息
        messagebox.showinfo("单词详情", f"单词: {word}\n\n详细信息功能开发中...")