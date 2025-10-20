# database.py
import pandas as pd
import sqlite3
import os
import logging
from base_config import DATABASE_CONFIG

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DictionaryDB:
    def __init__(self):
        self.csv_file_path = DATABASE_CONFIG['csv_file_path']
        self.df = None
        self._init_database()
    
    def _init_database(self):
        """初始化数据库连接和加载数据"""
        try:
            if not os.path.exists(self.csv_file_path):
                raise FileNotFoundError(f"CSV文件不存在: {self.csv_file_path}")
            
            logger.info(f"正在加载词典数据从: {self.csv_file_path}")
            
            # 读取CSV文件
            self.df = pd.read_csv(self.csv_file_path, encoding=DATABASE_CONFIG['encoding'])
            
            # 清理数据：确保word列是字符串类型
            self.df['word'] = self.df['word'].astype(str)
            
            logger.info(f"成功加载 {len(self.df)} 条词汇记录")
            
        except Exception as e:
            logger.error(f"加载数据失败: {e}")
            raise
    
    def search_word(self, word):
        """
        搜索单词
        
        Args:
            word (str): 要搜索的单词
            
        Returns:
            dict: 包含搜索结果的字典，如果没有找到返回None
        """
        if self.df is None or not word:
            return None
        
        try:
            # 精确匹配
            exact_match = self.df[self.df['word'].str.lower() == word.lower()]
            
            if not exact_match.empty:
                return self._format_result(exact_match.iloc[0])
            
            # 如果没有精确匹配，尝试模糊匹配（开头匹配）
            fuzzy_match = self.df[self.df['word'].str.lower().str.startswith(word.lower())]
            if not fuzzy_match.empty:
                return self._format_result(fuzzy_match.iloc[0])
            
            return None
            
        except Exception as e:
            logger.error(f"搜索单词时出错: {e}")
            return None
    
    def _format_result(self, row):
        """格式化查询结果"""
        try:
            return {
                'word': row.get('word', ''),
                'phonetic': row.get('phonetic', ''),
                'definition': row.get('definition', ''),
                'translation': row.get('translation', ''),
                'pos': row.get('pos', ''),  # 词性
                'collins': row.get('collins', ''),
                'oxford': row.get('oxford', ''),
                'tag': row.get('tag', ''),
                'bnc': row.get('bnc', ''),
                'frq': row.get('frq', ''),
                'exchange': row.get('exchange', '')
            }
        except Exception as e:
            logger.error(f"格式化结果时出错: {e}")
            return None
    
    def get_suggestions(self, prefix, limit=10):
        """
        获取单词建议列表
        
        Args:
            prefix (str): 前缀
            limit (int): 返回建议的最大数量
            
        Returns:
            list: 建议单词列表
        """
        if self.df is None or not prefix:
            return []
        
        try:
            suggestions = self.df[
                self.df['word'].str.lower().str.startswith(prefix.lower())
            ]['word'].head(limit).tolist()
            
            return suggestions
        except Exception as e:
            logger.error(f"获取建议时出错: {e}")
            return []
    
    def get_random_word(self):
        """获取随机单词（用于测试）"""
        if self.df is None:
            return None
        
        try:
            random_row = self.df.sample(n=1).iloc[0]
            return self._format_result(random_row)
        except Exception as e:
            logger.error(f"获取随机单词时出错: {e}")
            return None

# 创建全局数据库实例
db_instance = None

def get_database():
    """获取数据库实例（单例模式）"""
    global db_instance
    if db_instance is None:
        db_instance = DictionaryDB()
    return db_instance