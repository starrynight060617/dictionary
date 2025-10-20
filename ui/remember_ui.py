# ui/remember_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from config import get_ui_config
from memory_manager import get_memory_manager

logger = logging.getLogger(__name__)

# 动态获取配置
UI_CONFIG = get_ui_config()

class RememberUI:
    def __init__(self, parent_frame):
        """
        记忆功能界面
        
        Args:
            parent_frame: 父框架
        """
        self.parent = parent_frame
        self.memory_manager = get_memory_manager()
        self.setup_ui()
    
    def setup_ui(self):
        """设置记忆功能界面"""
        # 主框架
        main_frame = ttk.Frame(self.parent)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # 标题和统计
        self.create_header(main_frame)
        
        # 内容区域
        self.create_content_area(main_frame)
        
        # 初始加载数据
        self.refresh_display()
    
    def create_header(self, parent):
        """创建标题和统计信息区域"""
        header_frame = ttk.Frame(parent)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 标题
        title_label = ttk.Label(
            header_frame,
            text="单词记忆系统",
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'] + 2, 'bold')
        )
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        # 统计信息
        stats_frame = ttk.Frame(header_frame)
        stats_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.stats_var = tk.StringVar()
        stats_label = ttk.Label(stats_frame, textvariable=self.stats_var)
        stats_label.grid(row=0, column=0, sticky=tk.W)
        
        # 操作按钮
        button_frame = ttk.Frame(header_frame)
        button_frame.grid(row=0, column=1, rowspan=2, sticky=tk.E)
        
        # 修复语法错误：添加缺失的引号
        ttk.Button(
            button_frame,
            text="开始复习",
            command=self.start_review
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            button_frame,
            text="添加单词",
            command=self.show_add_word_dialog
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            button_frame,
            text="刷新",
            command=self.refresh_display
        ).pack(side=tk.LEFT)
    
    def create_content_area(self, parent):
        """创建内容显示区域"""
        # 创建笔记本（选项卡）
        self.notebook = ttk.Notebook(parent)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 所有单词标签页
        self.all_words_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.all_words_frame, text="所有单词")
        
        # 需要复习的单词标签页
        self.review_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.review_frame, text="需要复习")
        
        self.setup_all_words_tab()
        self.setup_review_tab()
    
    def setup_all_words_tab(self):
        """设置所有单词标签页"""
        # 创建树形视图显示所有单词
        columns = ('word', 'mastery', 'review_count', 'next_review', 'added_date')
        self.words_tree = ttk.Treeview(
            self.all_words_frame,
            columns=columns,
            show='headings',
            height=15
        )
        
        # 设置列标题
        self.words_tree.heading('word', text='单词')
        self.words_tree.heading('mastery', text='掌握程度')
        self.words_tree.heading('review_count', text='复习次数')
        self.words_tree.heading('next_review', text='下次复习')
        self.words_tree.heading('added_date', text='添加时间')
        
        # 设置列宽
        self.words_tree.column('word', width=120)
        self.words_tree.column('mastery', width=80)
        self.words_tree.column('review_count', width=80)
        self.words_tree.column('next_review', width=100)
        self.words_tree.column('added_date', width=120)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(
            self.all_words_frame,
            orient=tk.VERTICAL,
            command=self.words_tree.yview
        )
        self.words_tree.configure(yscrollcommand=scrollbar.set)
        
        self.words_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 按钮框架
        button_frame = ttk.Frame(self.all_words_frame)
        button_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(
            button_frame,
            text="移除选中",
            command=self.remove_selected_word
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            button_frame,
            text="开始复习选中",
            command=self.review_selected_word
        ).pack(side=tk.LEFT)
        
        # 绑定事件
        self.words_tree.bind('<Double-Button-1>', lambda e: self.review_selected_word())
        
        # 配置网格权重
        self.all_words_frame.columnconfigure(0, weight=1)
        self.all_words_frame.rowconfigure(0, weight=1)
    
    def setup_review_tab(self):
        """设置复习标签页"""
        # 复习界面会在这里实现
        review_label = ttk.Label(
            self.review_frame,
            text="复习功能开发中...",
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        review_label.pack(expand=True)
    
    def refresh_display(self):
        """刷新显示"""
        self.update_statistics()
        self.update_words_tree()
    
    def update_statistics(self):
        """更新统计信息"""
        stats = self.memory_manager.get_statistics()
        stats_text = (
            f"总单词数: {stats['total_words']} | "
            f"待复习: {stats['words_for_review']} | "
            f"复习完成度: {stats['review_completion']:.1%}"
        )
        self.stats_var.set(stats_text)
    
    def update_words_tree(self):
        """更新单词树形视图"""
        # 清空现有数据
        for item in self.words_tree.get_children():
            self.words_tree.delete(item)
        
        # 添加新数据
        mastery_text = {0: "新单词", 1: "不熟悉", 2: "有点印象", 3: "一般", 4: "熟悉", 5: "已掌握"}
        
        for word_data in self.memory_manager.get_all_words():
            self.words_tree.insert('', tk.END, values=(
                word_data['word'],
                mastery_text[word_data['mastery_level']],
                word_data['review_count'],
                word_data['next_review'],
                word_data['added_date'][:16]  # 只显示到分钟
            ))
    
    def show_add_word_dialog(self):
        """显示添加单词对话框"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("添加单词到记忆列表")
        dialog.geometry("400x300")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        ttk.Label(dialog, text="单词:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        word_entry = ttk.Entry(dialog, width=30)
        word_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        ttk.Label(dialog, text="英文释义:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        definition_text = tk.Text(dialog, width=30, height=4)
        definition_text.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        ttk.Label(dialog, text="中文翻译:").grid(row=2, column=0, sticky=tk.W, pady=5, padx=5)
        translation_text = tk.Text(dialog, width=30, height=4)
        translation_text.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        def add_word():
            word = word_entry.get().strip()
            definition = definition_text.get(1.0, tk.END).strip()
            translation = translation_text.get(1.0, tk.END).strip()
            
            if not word:
                messagebox.showwarning("输入错误", "请输入单词")
                return
            
            if self.memory_manager.add_word(word, definition, translation):
                messagebox.showinfo("成功", f"已添加单词 '{word}' 到记忆列表")
                self.refresh_display()
                dialog.destroy()
            else:
                messagebox.showinfo("提示", f"单词 '{word}' 已在记忆列表中")
        
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="添加", command=add_word).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT)
        
        dialog.columnconfigure(1, weight=1)
        word_entry.focus_set()
    
    def remove_selected_word(self):
        """移除选中的单词"""
        selection = self.words_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择一个单词")
            return
        
        item = selection[0]
        word = self.words_tree.item(item)['values'][0]
        
        if messagebox.askyesno("确认", f"确定要从记忆列表中移除 '{word}' 吗？"):
            if self.memory_manager.remove_word(word):
                messagebox.showinfo("成功", f"已移除单词 '{word}'")
                self.refresh_display()
            else:
                messagebox.showerror("错误", f"移除单词 '{word}' 失败")
    
    def review_selected_word(self):
        """复习选中的单词"""
        selection = self.words_tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择一个单词")
            return
        
        item = selection[0]
        word = self.words_tree.item(item)['values'][0]
        self.show_review_dialog(word)
    
    def show_review_dialog(self, word):
        """显示复习对话框"""
        # 这里实现具体的复习界面
        messagebox.showinfo("复习", f"开始复习单词: {word}\n\n复习功能开发中...")
    
    def start_review(self):
        """开始复习"""
        review_words = self.memory_manager.get_words_for_review()
        if not review_words:
            messagebox.showinfo("提示", "目前没有需要复习的单词！")
            return
        
        messagebox.showinfo("开始复习", f"开始复习 {len(review_words)} 个单词\n\n复习功能开发中...")