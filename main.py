# main.py
import tkinter as tk
from tkinter import ttk
import logging
import sys
import os
from database import get_database
from search_history import get_search_history
from memory_manager import get_memory_manager
from test_manager import get_test_manager
from settings_manager import get_settings_manager
from ui.search_ui import SearchUI
from ui.remember_ui import RememberUI
from ui.test_ui import TestUI
from ui.settings_ui import SettingsUI
from config import get_ui_config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def set_window_icon(root):
    """设置窗口图标"""
    try:
        # 尝试加载图标文件
        icon_path = "pic.jpg"
        if os.path.exists(icon_path):
            # 创建PhotoImage对象（支持jpg格式）
            icon = tk.PhotoImage(file=icon_path)
            root.iconphoto(True, icon)
            logging.info("窗口图标设置成功")
        else:
            logging.warning("未找到图标文件 pic.jpg")
    except Exception as e:
        logging.error(f"设置窗口图标失败: {e}")

class MainApplication:
    def __init__(self, root):
        self.root = root
        self.settings_manager = get_settings_manager()
        self.setup_window()
        self.setup_ui()
        self.apply_ui_font()
    
    def setup_window(self):
        """设置主窗口"""
        # 从设置获取窗口大小
        ui_config = get_ui_config()
        self.root.title(ui_config['window_title'])
        self.root.geometry(ui_config['window_size'])
        self.root.minsize(900, 650)
        
        # 设置窗口图标
        set_window_icon(self.root)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def setup_ui(self):
        """设置主界面"""
        # 创建主框架
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(0, weight=1)
        
        # 创建笔记本（选项卡）
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 搜索标签页
        self.search_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.search_frame, text="词典搜索")
        self.search_frame.columnconfigure(0, weight=1)
        self.search_frame.rowconfigure(0, weight=1)
        
        # 记忆功能标签页
        self.remember_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.remember_frame, text="单词记忆")
        self.remember_frame.columnconfigure(0, weight=1)
        self.remember_frame.rowconfigure(0, weight=1)
        
        # 单词测试标签页
        self.test_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.test_frame, text="单词测试")
        self.test_frame.columnconfigure(0, weight=1)
        self.test_frame.rowconfigure(0, weight=1)
        
        # 设置标签页
        self.settings_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.settings_frame, text="设置")
        self.settings_frame.columnconfigure(0, weight=1)
        self.settings_frame.rowconfigure(0, weight=1)
        
        # 初始化各个界面
        self.search_ui = SearchUI(self.search_frame, self.switch_to_remember_tab)
        self.remember_ui = RememberUI(self.remember_frame)
        self.test_ui = TestUI(self.test_frame)
        self.settings_ui = SettingsUI(self.settings_frame, self.on_settings_applied)
    
    def apply_ui_font(self):
        """应用UI字体设置到所有控件"""
        try:
            font_family = self.settings_manager.get_setting('ui_font_family')
            font_size = self.settings_manager.get_setting('ui_font_size')
            
            # 创建样式
            style = ttk.Style()
            
            # 设置所有ttk控件的字体
            style.configure('.', font=(font_family, font_size))
            
            # 设置特定控件的字体
            style.configure('TButton', font=(font_family, font_size))
            style.configure('TLabel', font=(font_family, font_size))
            style.configure('TEntry', font=(font_family, font_size))
            style.configure('TCombobox', font=(font_family, font_size))
            style.configure('TSpinbox', font=(font_family, font_size))
            style.configure('TNotebook', font=(font_family, font_size))
            style.configure('TNotebook.Tab', font=(font_family, font_size))
            style.configure('Treeview', font=(font_family, font_size))
            style.configure('Treeview.Heading', font=(font_family, font_size))
            
            logging.info(f"已应用UI字体: {font_family} {font_size}")
            
        except Exception as e:
            logging.error(f"应用UI字体失败: {e}")
    
    def switch_to_remember_tab(self):
        """切换到记忆功能标签页"""
        self.notebook.select(1)
    
    def on_settings_applied(self, new_settings):
        """设置应用后的回调函数"""
        if 'window_size' in new_settings:
            self.root.geometry(new_settings['window_size'])
        
        if 'ui_font_family' in new_settings or 'ui_font_size' in new_settings:
            self.apply_ui_font()

def main():
    """主函数"""
    try:
        print("正在初始化应用设置...")
        settings_manager = get_settings_manager()
        print("应用设置初始化成功")
        
        print("正在初始化词典数据库...")
        db = get_database()
        print(f"数据库初始化成功，共加载 {len(db.df)} 条记录")
        
        print("正在初始化搜索历史...")
        history = get_search_history()
        print(f"搜索历史初始化成功，已有 {len(history.history)} 条记录")
        
        print("正在初始化记忆管理...")
        memory_manager = get_memory_manager()
        print(f"记忆管理初始化成功，已有 {len(memory_manager.memory_words)} 个记忆单词")
        
        print("正在初始化测试管理...")
        test_manager = get_test_manager()
        print("测试管理初始化成功")
        
        print("正在启动用户界面...")
        root = tk.Tk()
        app = MainApplication(root)
        
        print("应用程序启动完成")
        root.mainloop()
        
    except Exception as e:
        logging.error(f"应用程序启动失败: {e}")
        print(f"错误: {e}")
        input("按回车键退出...")
        sys.exit(1)

if __name__ == "__main__":
    main()