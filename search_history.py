# search_history.py
import json
import os
import logging
from datetime import datetime
from config import BASE_DIR

logger = logging.getLogger(__name__)

class SearchHistory:
    def __init__(self):
        self.history_file = os.path.join(BASE_DIR, 'search_history.json')
        self.history = []
        self.max_records = 100  # 最大记录数
        self._load_history()
    
    def _load_history(self):
        """加载搜索历史"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
                logger.info(f"加载了 {len(self.history)} 条搜索记录")
            else:
                self.history = []
                logger.info("创建新的搜索历史文件")
        except Exception as e:
            logger.error(f"加载搜索历史失败: {e}")
            self.history = []
    
    def _save_history(self):
        """保存搜索历史到文件"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存搜索历史失败: {e}")
    
    def add_record(self, word, found=True, result_data=None):
        """
        添加搜索记录
        
        Args:
            word (str): 搜索的单词
            found (bool): 是否找到
            result_data (dict): 搜索结果数据
        """
        try:
            record = {
                'word': word,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'found': found,
                'definition': result_data.get('definition', '') if result_data else '',
                'translation': result_data.get('translation', '') if result_data else ''
            }
            
            # 移除重复的最近搜索记录（保留最新的）
            self.history = [r for r in self.history if r['word'] != word]
            
            # 添加到开头（最新的在前面）
            self.history.insert(0, record)
            
            # 限制记录数量
            if len(self.history) > self.max_records:
                self.history = self.history[:self.max_records]
            
            self._save_history()
            logger.debug(f"添加搜索记录: {word}")
            
        except Exception as e:
            logger.error(f"添加搜索记录失败: {e}")
    
    def get_recent_searches(self, limit=20):
        """
        获取最近的搜索记录
        
        Args:
            limit (int): 返回的记录数量
            
        Returns:
            list: 搜索记录列表
        """
        return self.history[:limit]
    
    def get_search_count(self, word):
        """
        获取某个单词的搜索次数
        
        Args:
            word (str): 单词
            
        Returns:
            int: 搜索次数
        """
        return len([r for r in self.history if r['word'].lower() == word.lower()])
    
    def clear_history(self):
        """清空搜索历史"""
        self.history = []
        self._save_history()
        logger.info("搜索历史已清空")
    
    def export_history(self, file_path):
        """
        导出搜索历史
        
        Args:
            file_path (str): 导出文件路径
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            logger.info(f"搜索历史已导出到: {file_path}")
            return True
        except Exception as e:
            logger.error(f"导出搜索历史失败: {e}")
            return False
    
    def get_statistics(self):
        """
        获取搜索统计信息
        
        Returns:
            dict: 统计信息
        """
        total_searches = len(self.history)
        successful_searches = len([r for r in self.history if r['found']])
        failed_searches = total_searches - successful_searches
        
        # 最常搜索的单词
        word_counts = {}
        for record in self.history:
            word = record['word']
            word_counts[word] = word_counts.get(word, 0) + 1
        
        most_searched = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_searches': total_searches,
            'successful_searches': successful_searches,
            'failed_searches': failed_searches,
            'success_rate': successful_searches / total_searches if total_searches > 0 else 0,
            'most_searched_words': most_searched
        }

# 创建全局历史记录实例
history_instance = None

def get_search_history():
    """获取搜索历史实例（单例模式）"""
    global history_instance
    if history_instance is None:
        history_instance = SearchHistory()
    return history_instance