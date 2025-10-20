# ui/search_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from config import get_ui_config, get_history_config
from database import get_database
from search_history import get_search_history

logger = logging.getLogger(__name__)

# 动态获取配置
UI_CONFIG = get_ui_config()
HISTORY_CONFIG = get_history_config()

logger = logging.getLogger(__name__)

class SearchUI:
    def __init__(self, parent_frame, open_remember_callback=None):
        """
        搜索界面
        
        Args:
            parent_frame: 父框架
            open_remember_callback: 打开记忆功能的回调函数
        """
        self.parent = parent_frame
        self.open_remember_callback = open_remember_callback
        self.db = get_database()
        self.history = get_search_history()
        self.setup_ui()
        self.setup_bindings()
    
    def setup_ui(self):
        """设置搜索界面"""
        self.create_search_section()
        self.create_content_frame()
        self.create_status_bar()
    
    def create_search_section(self):
        """创建搜索区域"""
        search_frame = ttk.Frame(self.parent)
        search_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        search_frame.columnconfigure(1, weight=1)
        
        # 搜索标签
        ttk.Label(search_frame, text="输入英文单词:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        
        # 搜索输入框
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            search_frame, 
            textvariable=self.search_var, 
            width=30,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        self.search_entry.grid(
            row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0)
        )
        
        # 搜索按钮
        self.search_button = ttk.Button(
            search_frame, 
            text="搜索", 
            command=self.perform_search
        )
        self.search_button.grid(row=0, column=2, padx=(5, 0), pady=5)
        
        # 清空按钮
        self.clear_button = ttk.Button(
            search_frame, 
            text="清空", 
            command=self.clear_all
        )
        self.clear_button.grid(row=0, column=3, padx=(5, 0), pady=5)
        
        # 历史记录按钮
        self.history_button = ttk.Button(
            search_frame,
            text="搜索历史",
            command=self.show_history_dialog
        )
        self.history_button.grid(row=0, column=4, padx=(5, 0), pady=5)
        
        # 记忆功能按钮
        if self.open_remember_callback:
            self.remember_button = ttk.Button(
                search_frame,
                text="记忆功能",
                command=self.open_remember_callback
            )
            self.remember_button.grid(row=0, column=5, padx=(5, 0), pady=5)
    
    def create_content_frame(self):
        """创建内容框架（分割为结果和历史）"""
        self.content_frame = ttk.Frame(self.parent)
        self.content_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.content_frame.columnconfigure(0, weight=3)
        self.content_frame.columnconfigure(1, weight=1)
        self.content_frame.rowconfigure(0, weight=1)
        
        self.create_result_section()
        self.create_history_section()
    
    def create_result_section(self):
        """创建结果显示区域"""
        # 结果框架
        result_frame = ttk.LabelFrame(self.content_frame, text="词典结果", padding="10")
        result_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        # 创建文本框和滚动条
        self.text_display = tk.Text(
            result_frame, 
            wrap=tk.WORD, 
            width=60, 
            height=20, 
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size']),
            relief=tk.FLAT,
            bg='#f5f5f5'
        )
        
        # 滚动条
        scrollbar = ttk.Scrollbar(
            result_frame, 
            orient=tk.VERTICAL, 
            command=self.text_display.yview
        )
        self.text_display.configure(yscrollcommand=scrollbar.set)
        
        self.text_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
    
    def create_history_section(self):
        """创建搜索历史区域"""
        # 历史框架
        history_frame = ttk.LabelFrame(self.content_frame, text="最近搜索", padding="10")
        history_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        
        # 创建历史列表和滚动条
        self.history_listbox = tk.Listbox(
            history_frame,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'] - 1),
            relief=tk.FLAT,
            bg='#fafafa'
        )
        
        history_scrollbar = ttk.Scrollbar(
            history_frame,
            orient=tk.VERTICAL,
            command=self.history_listbox.yview
        )
        self.history_listbox.configure(yscrollcommand=history_scrollbar.set)
        
        self.history_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        history_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 历史记录操作按钮框架
        history_buttons_frame = ttk.Frame(history_frame)
        history_buttons_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(
            history_buttons_frame,
            text="查看详情",
            command=self.show_selected_history
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            history_buttons_frame,
            text="添加到记忆",
            command=self.add_to_memory
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            history_buttons_frame,
            text="清除历史",
            command=self.clear_history
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            history_buttons_frame,
            text="刷新",
            command=self.refresh_history
        ).pack(side=tk.LEFT)
        
        # 绑定历史列表事件
        self.history_listbox.bind('<Double-Button-1>', lambda e: self.show_selected_history())
        
        # 初始加载历史记录
        self.refresh_history()
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_var = tk.StringVar()
        self.status_var.set("就绪 - 输入单词开始查询")
        status_bar = ttk.Label(
            self.parent, 
            textvariable=self.status_var, 
            relief=tk.SUNKEN
        )
        status_bar.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
    
    def setup_bindings(self):
        """设置事件绑定"""
        self.search_entry.bind('<Return>', lambda event: self.perform_search())
        self.search_var.trace('w', self.on_search_change)
        self.search_entry.focus_set()
    
    def on_search_change(self, *args):
        """处理搜索框内容变化"""
        if hasattr(self, 'search_job'):
            self.root.after_cancel(self.search_job)
        self.search_job = self.parent.after(500, self.perform_search)
    
    def perform_search(self):
        """执行搜索操作"""
        search_term = self.search_var.get().strip()
        
        if not search_term:
            self.clear_display()
            self.update_status("就绪 - 输入单词开始查询")
            return
        
        self.update_status(f"正在搜索: {search_term}")
        
        try:
            result = self.db.search_word(search_term)
            
            if result:
                self.display_result(result)
                self.update_status(f"找到单词: {result['word']}")
                # 添加到搜索历史
                self.history.add_record(search_term, found=True, result_data=result)
            else:
                self.display_not_found(search_term)
                self.update_status(f"未找到单词: {search_term}")
                # 添加到搜索历史（未找到）
                self.history.add_record(search_term, found=False)
            
            # 刷新历史记录显示
            self.refresh_history()
                
        except Exception as e:
            logger.error(f"搜索过程中出错: {e}")
            messagebox.showerror("错误", f"搜索过程中出现错误: {e}")
            self.update_status("搜索出错")
    
    def display_result(self, result):
        """在文本框中显示搜索结果"""
        self.clear_display()
        
        display_text = f"""
单词: {result['word']}

音标: {result.get('phonetic', '无')}

词性: {result.get('pos', '无')}

英文释义:
{result.get('definition', '无')}

中文翻译:
{result.get('translation', '无')}

其他信息:
- Collins星级: {result.get('collins', '无')}
- Oxford核心词汇: {result.get('oxford', '无')}
- 标签: {result.get('tag', '无')}
- 词形变化: {result.get('exchange', '无')}
"""
        self.text_display.insert(tk.END, display_text.strip())
    
    def display_not_found(self, word):
        """显示未找到单词的信息"""
        self.clear_display()
        self.text_display.insert(
            tk.END, 
            f"未找到单词: '{word}'\n\n请检查拼写或尝试搜索其他单词。"
        )
    
    def refresh_history(self):
        """刷新历史记录显示"""
        self.history_listbox.delete(0, tk.END)
        recent_searches = self.history.get_recent_searches(HISTORY_CONFIG['max_history_items'])
        
        for record in recent_searches:
            status = "✓" if record['found'] else "✗"
            timestamp = record['timestamp'][11:16] if HISTORY_CONFIG['show_timestamp'] else ""
            display_text = f"{status} {record['word']}"
            if timestamp:
                display_text += f" ({timestamp})"
            self.history_listbox.insert(tk.END, display_text)
    
    def show_selected_history(self):
        """显示选中的历史记录详情"""
        selection = self.history_listbox.curselection()
        if not selection:
            messagebox.showinfo("提示", "请先选择一个搜索记录")
            return
        
        index = selection[0]
        recent_searches = self.history.get_recent_searches(HISTORY_CONFIG['max_history_items'])
        
        if index < len(recent_searches):
            record = recent_searches[index]
            self.search_var.set(record['word'])
            self.perform_search()
    
    def add_to_memory(self):
        """将选中的单词添加到记忆列表"""
        selection = self.history_listbox.curselection()
        if not selection:
            messagebox.showinfo("提示", "请先选择一个搜索记录")
            return
        
        index = selection[0]
        recent_searches = self.history.get_recent_searches(HISTORY_CONFIG['max_history_items'])
        
        if index < len(recent_searches):
            record = recent_searches[index]
            word = record['word']
            
            # 这里会调用记忆管理模块
            # 先显示一个提示，等记忆功能实现后再完善
            messagebox.showinfo("提示", f"已将 '{word}' 添加到记忆列表")
    
    def clear_history(self):
        """清空搜索历史"""
        if messagebox.askyesno("确认", "确定要清空所有搜索历史吗？"):
            self.history.clear_history()
            self.refresh_history()
            messagebox.showinfo("成功", "搜索历史已清空")
    
    def show_history_dialog(self):
        """显示详细的历史记录对话框"""
        history_dialog = tk.Toplevel(self.parent)
        history_dialog.title("搜索历史统计")
        history_dialog.geometry("500x400")
        history_dialog.transient(self.parent)
        history_dialog.grab_set()
        
        # 获取统计信息
        stats = self.history.get_statistics()
        
        # 创建文本框显示详细信息
        text_widget = tk.Text(history_dialog, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 添加统计信息
        text_widget.insert(tk.END, "=== 搜索历史统计 ===\n\n")
        text_widget.insert(tk.END, f"总搜索次数: {stats['total_searches']}\n")
        text_widget.insert(tk.END, f"成功找到: {stats['successful_searches']}\n")
        text_widget.insert(tk.END, f"未找到: {stats['failed_searches']}\n")
        text_widget.insert(tk.END, f"成功率: {stats['success_rate']:.1%}\n\n")
        
        text_widget.insert(tk.END, "最常搜索的单词:\n")
        for word, count in stats['most_searched_words']:
            text_widget.insert(tk.END, f"  {word}: {count} 次\n")
        
        text_widget.insert(tk.END, "\n最近搜索记录:\n")
        for record in self.history.get_recent_searches(10):
            status = "找到" if record['found'] else "未找到"
            text_widget.insert(tk.END, f"  {record['timestamp']} - {record['word']} ({status})\n")
        
        text_widget.config(state=tk.DISABLED)
        
        # 关闭按钮
        ttk.Button(
            history_dialog,
            text="关闭",
            command=history_dialog.destroy
        ).pack(pady=10)
    
    def clear_display(self):
        """清空显示区域"""
        self.text_display.delete(1.0, tk.END)
    
    def clear_all(self):
        """清空搜索框和显示区域"""
        self.search_var.set("")
        self.clear_display()
        self.update_status("就绪 - 输入单词开始查询")
        self.search_entry.focus_set()
    
    def update_status(self, message):
        """更新状态栏"""
        self.status_var.set(message)