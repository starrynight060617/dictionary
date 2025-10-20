# settings_manager.py
import json
import os
import logging
from base_config import BASE_DIR

logger = logging.getLogger(__name__)

class SettingsManager:
    def __init__(self):
        self.settings_file = os.path.join(BASE_DIR, 'app_settings.json')
        self.default_settings = {
            'window_size': '1100x800',
            'font_family': 'Microsoft YaHei',
            'font_size': 10,
            'theme': 'default',
            'auto_save_history': True,
            'max_history_items': 50,
            'show_phonetic': True,
            'show_example_sentences': False,
            'test_default_words': 10,
            'test_choices_count': 4,
            'memory_review_intervals': [1, 3, 7, 14, 30],
            'ui_font_family': 'Microsoft YaHei',  # 新增：UI字体家族
            'ui_font_size': 9,  # 新增：UI字体大小
        }
        self.current_settings = self.default_settings.copy()
        self._load_settings()
    
    def _load_settings(self):
        """加载设置"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    saved_settings = json.load(f)
                    # 合并保存的设置和默认设置
                    self.current_settings.update(saved_settings)
                logger.info("应用设置加载成功")
            else:
                logger.info("使用默认应用设置")
        except Exception as e:
            logger.error(f"加载应用设置失败: {e}")
            self.current_settings = self.default_settings.copy()
    
    def save_settings(self):
        """保存设置到文件"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.current_settings, f, ensure_ascii=False, indent=2)
            logger.info("应用设置保存成功")
            return True
        except Exception as e:
            logger.error(f"保存应用设置失败: {e}")
            return False
    
    def get_setting(self, key):
        """获取设置值"""
        return self.current_settings.get(key, self.default_settings.get(key))
    
    def set_setting(self, key, value):
        """设置单个配置项"""
        self.current_settings[key] = value
        return self.save_settings()
    
    def update_settings(self, new_settings):
        """批量更新设置"""
        self.current_settings.update(new_settings)
        return self.save_settings()
    
    def reset_to_defaults(self):
        """重置为默认设置"""
        self.current_settings = self.default_settings.copy()
        return self.save_settings()
    
    def get_window_size(self):
        """获取窗口尺寸"""
        size_str = self.get_setting('window_size')
        try:
            width, height = map(int, size_str.split('x'))
            return width, height
        except:
            return 1100, 800
    
    def set_window_size(self, width, height):
        """设置窗口尺寸"""
        size_str = f"{width}x{height}"
        return self.set_setting('window_size', size_str)
    
    def get_ui_font(self):
        """获取UI字体"""
        return (self.get_setting('ui_font_family'), self.get_setting('ui_font_size'))
    
    def set_ui_font(self, font_family, font_size):
        """设置UI字体"""
        self.set_setting('ui_font_family', font_family)
        return self.set_setting('ui_font_size', font_size)
    
    def get_available_fonts(self):
        """获取可用的字体列表"""
        return [
            'Microsoft YaHei',
            'SimHei',
            'KaiTi',
            'FangSong',
            'Arial',
            'Times New Roman',
            'Courier New',
            'Tahoma',
            'Verdana'
        ]
    
    def get_available_themes(self):
        """获取可用的主题列表"""
        return ['default', 'light', 'dark', 'blue', 'green']

# 创建全局设置管理实例
settings_instance = None

def get_settings_manager():
    """获取设置管理实例（单例模式）"""
    global settings_instance
    if settings_instance is None:
        settings_instance = SettingsManager()
    return settings_instance