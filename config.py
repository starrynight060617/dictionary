# config.py
from base_config import BASE_DIR, DATA_DIR, CSV_FILE_PATH, DATABASE_CONFIG
from settings_manager import get_settings_manager

# 获取设置管理器
settings_manager = get_settings_manager()

# UI配置 - 从设置管理器获取
def get_ui_config():
    """动态获取UI配置"""
    return {
        'window_title': 'starry_night词典 - V2.0 - 基于ECDICT-master',
        'window_size': settings_manager.get_setting('window_size'),
        'font_family': settings_manager.get_setting('font_family'),
        'font_size': settings_manager.get_setting('font_size'),
        'theme': settings_manager.get_setting('theme')
    }

# 搜索历史配置
def get_history_config():
    """动态获取历史配置"""
    return {
        'max_history_items': settings_manager.get_setting('max_history_items'),
        'show_timestamp': True,
        'auto_save': settings_manager.get_setting('auto_save_history')
    }

# 记忆功能配置
def get_memory_config():
    """动态获取记忆配置"""
    return {
        'review_intervals': settings_manager.get_setting('memory_review_intervals'),
        'max_review_per_session': 20,
        'auto_save': True
    }

# 测试功能配置
def get_test_config():
    """动态获取测试配置"""
    return {
        'min_words': 5,
        'max_words': 50,
        'default_words': settings_manager.get_setting('test_default_words'),
        'choices_per_question': settings_manager.get_setting('test_choices_count')
    }

# 导出配置函数（兼容旧代码）
UI_CONFIG = get_ui_config()
HISTORY_CONFIG = get_history_config()
MEMORY_CONFIG = get_memory_config()
TEST_CONFIG = get_test_config()