# ui/settings_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from settings_manager import get_settings_manager

logger = logging.getLogger(__name__)

class SettingsUI:
    def __init__(self, parent_frame, apply_callback=None):
        """
        设置界面
        
        Args:
            parent_frame: 父框架
            apply_callback: 应用设置后的回调函数
        """
        self.parent = parent_frame
        self.settings_manager = get_settings_manager()
        self.apply_callback = apply_callback
        self.unsaved_changes = False
        self.setup_ui()
    
    def setup_ui(self):
        """设置设置界面"""
        # 主框架
        main_frame = ttk.Frame(self.parent)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(1, weight=1)
        
        # 创建笔记本（选项卡）
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 界面设置标签页
        self.interface_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.interface_frame, text="界面设置")
        
        # 字体设置标签页
        self.font_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.font_frame, text="字体设置")
        
        # 功能设置标签页
        self.function_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.function_frame, text="功能设置")
        
        # 初始化各个设置标签页
        self.setup_interface_tab()
        self.setup_font_tab()
        self.setup_function_tab()
        
        # 按钮区域
        self.create_buttons_area(main_frame)
        
        # 配置网格权重
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
    
    def setup_interface_tab(self):
        """设置界面设置标签页"""
        # 窗口大小设置
        size_frame = ttk.LabelFrame(self.interface_frame, text="窗口大小", padding="10")
        size_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        size_frame.columnconfigure(1, weight=1)
        
        ttk.Label(size_frame, text="窗口尺寸:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        # 宽度设置
        ttk.Label(size_frame, text="宽度:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.width_var = tk.StringVar(value=str(self.settings_manager.get_window_size()[0]))
        width_spinbox = ttk.Spinbox(
            size_frame,
            from_=800,
            to=2000,
            textvariable=self.width_var,
            width=8,
            command=self.on_setting_changed
        )
        width_spinbox.grid(row=1, column=1, sticky=tk.W, pady=2, padx=(5, 0))
        width_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
        
        # 高度设置
        ttk.Label(size_frame, text="高度:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.height_var = tk.StringVar(value=str(self.settings_manager.get_window_size()[1]))
        height_spinbox = ttk.Spinbox(
            size_frame,
            from_=600,
            to=1500,
            textvariable=self.height_var,
            width=8,
            command=self.on_setting_changed
        )
        height_spinbox.grid(row=2, column=1, sticky=tk.W, pady=2, padx=(5, 0))
        height_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
        
        # 主题设置
        theme_frame = ttk.LabelFrame(self.interface_frame, text="主题设置", padding="10")
        theme_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        theme_frame.columnconfigure(1, weight=1)
        
        ttk.Label(theme_frame, text="界面主题:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.theme_var = tk.StringVar(value=self.settings_manager.get_setting('theme'))
        theme_combo = ttk.Combobox(
            theme_frame,
            textvariable=self.theme_var,
            values=self.settings_manager.get_available_themes(),
            state='readonly',
            width=20
        )
        theme_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        theme_combo.bind('<<ComboboxSelected>>', lambda e: self.on_setting_changed())
    
    def setup_font_tab(self):
        """设置字体设置标签页"""
        # 内容字体设置
        content_font_frame = ttk.LabelFrame(self.font_frame, text="内容字体", padding="10")
        content_font_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        content_font_frame.columnconfigure(1, weight=1)
        
        ttk.Label(content_font_frame, text="内容字体家族:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.font_family_var = tk.StringVar(value=self.settings_manager.get_setting('font_family'))
        font_family_combo = ttk.Combobox(
            content_font_frame,
            textvariable=self.font_family_var,
            values=self.settings_manager.get_available_fonts(),
            state='readonly',
            width=20
        )
        font_family_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        font_family_combo.bind('<<ComboboxSelected>>', lambda e: self.on_setting_changed())
        
        ttk.Label(content_font_frame, text="内容字体大小:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.font_size_var = tk.StringVar(value=str(self.settings_manager.get_setting('font_size')))
        font_size_spinbox = ttk.Spinbox(
            content_font_frame,
            from_=8,
            to=20,
            textvariable=self.font_size_var,
            width=8,
            command=self.on_setting_changed
        )
        font_size_spinbox.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        font_size_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
        
        # UI字体设置
        ui_font_frame = ttk.LabelFrame(self.font_frame, text="界面字体", padding="10")
        ui_font_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        ui_font_frame.columnconfigure(1, weight=1)
        
        ttk.Label(ui_font_frame, text="界面字体家族:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.ui_font_family_var = tk.StringVar(value=self.settings_manager.get_setting('ui_font_family'))
        ui_font_family_combo = ttk.Combobox(
            ui_font_frame,
            textvariable=self.ui_font_family_var,
            values=self.settings_manager.get_available_fonts(),
            state='readonly',
            width=20
        )
        ui_font_family_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        ui_font_family_combo.bind('<<ComboboxSelected>>', lambda e: self.on_setting_changed())
        
        ttk.Label(ui_font_frame, text="界面字体大小:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.ui_font_size_var = tk.StringVar(value=str(self.settings_manager.get_setting('ui_font_size')))
        ui_font_size_spinbox = ttk.Spinbox(
            ui_font_frame,
            from_=8,
            to=16,
            textvariable=self.ui_font_size_var,
            width=8,
            command=self.on_setting_changed
        )
        ui_font_size_spinbox.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        ui_font_size_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
        
        # 字体预览
        preview_frame = ttk.LabelFrame(self.font_frame, text="字体预览", padding="10")
        preview_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.preview_var = tk.StringVar()
        self.preview_var.set("这是字体预览效果 - This is font preview")
        preview_label = ttk.Label(
            preview_frame,
            textvariable=self.preview_var,
            font=(self.ui_font_family_var.get(), self.ui_font_size_var.get())
        )
        preview_label.grid(row=0, column=0, sticky=tk.W)
        
        # 绑定字体变化事件来更新预览
        self.ui_font_family_var.trace('w', self.update_font_preview)
        self.ui_font_size_var.trace('w', self.update_font_preview)
    
    def setup_function_tab(self):
        """设置功能设置标签页"""
        # 搜索历史设置
        history_frame = ttk.LabelFrame(self.function_frame, text="搜索历史", padding="10")
        history_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        history_frame.columnconfigure(1, weight=1)
        
        self.auto_save_var = tk.BooleanVar(value=self.settings_manager.get_setting('auto_save_history'))
        auto_save_check = ttk.Checkbutton(
            history_frame,
            text="自动保存搜索历史",
            variable=self.auto_save_var,
            command=self.on_setting_changed
        )
        auto_save_check.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(history_frame, text="最大历史记录数:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.max_history_var = tk.StringVar(value=str(self.settings_manager.get_setting('max_history_items')))
        max_history_spinbox = ttk.Spinbox(
            history_frame,
            from_=10,
            to=500,
            textvariable=self.max_history_var,
            width=8,
            command=self.on_setting_changed
        )
        max_history_spinbox.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        max_history_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
        
        # 显示设置
        display_frame = ttk.LabelFrame(self.function_frame, text="显示设置", padding="10")
        display_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        display_frame.columnconfigure(1, weight=1)
        
        self.show_phonetic_var = tk.BooleanVar(value=self.settings_manager.get_setting('show_phonetic'))
        phonetic_check = ttk.Checkbutton(
            display_frame,
            text="显示音标",
            variable=self.show_phonetic_var,
            command=self.on_setting_changed
        )
        phonetic_check.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        self.show_examples_var = tk.BooleanVar(value=self.settings_manager.get_setting('show_example_sentences'))
        examples_check = ttk.Checkbutton(
            display_frame,
            text="显示例句",
            variable=self.show_examples_var,
            command=self.on_setting_changed
        )
        examples_check.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # 测试功能设置
        test_frame = ttk.LabelFrame(self.function_frame, text="测试功能", padding="10")
        test_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        test_frame.columnconfigure(1, weight=1)
        
        ttk.Label(test_frame, text="默认测试单词数:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.test_words_var = tk.StringVar(value=str(self.settings_manager.get_setting('test_default_words')))
        test_words_spinbox = ttk.Spinbox(
            test_frame,
            from_=5,
            to=50,
            textvariable=self.test_words_var,
            width=8,
            command=self.on_setting_changed
        )
        test_words_spinbox.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        test_words_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
        
        ttk.Label(test_frame, text="选择题选项数:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.test_choices_var = tk.StringVar(value=str(self.settings_manager.get_setting('test_choices_count')))
        test_choices_spinbox = ttk.Spinbox(
            test_frame,
            from_=2,
            to=6,
            textvariable=self.test_choices_var,
            width=8,
            command=self.on_setting_changed
        )
        test_choices_spinbox.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        test_choices_spinbox.bind('<KeyRelease>', lambda e: self.on_setting_changed())
    
    def create_buttons_area(self, parent):
        """创建按钮区域"""
        buttons_frame = ttk.Frame(parent)
        buttons_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        # 应用按钮
        self.apply_button = ttk.Button(
            buttons_frame,
            text="应用设置",
            command=self.apply_settings,
            state='disabled'
        )
        self.apply_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 重置按钮
        ttk.Button(
            buttons_frame,
            text="重置默认",
            command=self.reset_to_defaults
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        # 取消按钮
        ttk.Button(
            buttons_frame,
            text="取消",
            command=self.cancel_changes
        ).pack(side=tk.LEFT)
    
    def update_font_preview(self, *args):
        """更新字体预览"""
        try:
            font_family = self.ui_font_family_var.get()
            font_size = int(self.ui_font_size_var.get())
            
            # 更新预览标签的字体
            for widget in self.font_frame.winfo_children():
                if isinstance(widget, ttk.LabelFrame) and widget.cget('text') == '字体预览':
                    for child in widget.winfo_children():
                        if isinstance(child, ttk.Label):
                            child.configure(font=(font_family, font_size))
                            break
                    break
            
            self.on_setting_changed()
        except ValueError:
            pass
    
    def on_setting_changed(self):
        """设置发生变化时的处理"""
        self.unsaved_changes = True
        self.apply_button.state(['!disabled'])
    
    def get_current_settings(self):
        """获取当前界面中的设置值"""
        try:
            settings = {
                'window_size': f"{self.width_var.get()}x{self.height_var.get()}",
                'font_family': self.font_family_var.get(),
                'font_size': int(self.font_size_var.get()),
                'ui_font_family': self.ui_font_family_var.get(),
                'ui_font_size': int(self.ui_font_size_var.get()),
                'theme': self.theme_var.get(),
                'auto_save_history': self.auto_save_var.get(),
                'max_history_items': int(self.max_history_var.get()),
                'show_phonetic': self.show_phonetic_var.get(),
                'show_example_sentences': self.show_examples_var.get(),
                'test_default_words': int(self.test_words_var.get()),
                'test_choices_count': int(self.test_choices_var.get())
            }
            return settings
        except ValueError as e:
            logger.error(f"设置值转换错误: {e}")
            return None
    
    def apply_settings(self):
        """应用设置"""
        new_settings = self.get_current_settings()
        if new_settings is None:
            messagebox.showerror("错误", "设置值无效，请检查输入")
            return
        
        if self.settings_manager.update_settings(new_settings):
            self.unsaved_changes = False
            self.apply_button.state(['disabled'])
            messagebox.showinfo("成功", "设置已应用成功")
            
            # 调用回调函数通知主程序
            if self.apply_callback:
                self.apply_callback(new_settings)
        else:
            messagebox.showerror("错误", "保存设置失败")
    
    def reset_to_defaults(self):
        """重置为默认设置"""
        if messagebox.askyesno("确认", "确定要重置所有设置为默认值吗？"):
            if self.settings_manager.reset_to_defaults():
                # 更新界面显示
                self.update_ui_from_settings()
                self.unsaved_changes = False
                self.apply_button.state(['disabled'])
                messagebox.showinfo("成功", "已重置为默认设置")
                
                # 调用回调函数
                if self.apply_callback:
                    self.apply_callback(self.settings_manager.current_settings)
            else:
                messagebox.showerror("错误", "重置设置失败")
    
    def cancel_changes(self):
        """取消更改"""
        if self.unsaved_changes:
            if not messagebox.askyesno("确认", "有未保存的更改，确定要取消吗？"):
                return
        
        # 恢复当前设置到界面
        self.update_ui_from_settings()
        self.unsaved_changes = False
        self.apply_button.state(['disabled'])
    
    def update_ui_from_settings(self):
        """从设置更新界面显示"""
        # 窗口大小
        width, height = self.settings_manager.get_window_size()
        self.width_var.set(str(width))
        self.height_var.set(str(height))
        
        # 字体设置
        self.font_family_var.set(self.settings_manager.get_setting('font_family'))
        self.font_size_var.set(str(self.settings_manager.get_setting('font_size')))
        self.ui_font_family_var.set(self.settings_manager.get_setting('ui_font_family'))
        self.ui_font_size_var.set(str(self.settings_manager.get_setting('ui_font_size')))
        
        # 主题设置
        self.theme_var.set(self.settings_manager.get_setting('theme'))
        
        # 功能设置
        self.auto_save_var.set(self.settings_manager.get_setting('auto_save_history'))
        self.max_history_var.set(str(self.settings_manager.get_setting('max_history_items')))
        self.show_phonetic_var.set(self.settings_manager.get_setting('show_phonetic'))
        self.show_examples_var.set(self.settings_manager.get_setting('show_example_sentences'))
        self.test_words_var.set(str(self.settings_manager.get_setting('test_default_words')))
        self.test_choices_var.set(str(self.settings_manager.get_setting('test_choices_count')))
        
        # 更新字体预览
        self.update_font_preview()