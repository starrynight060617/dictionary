# memory_manager.py
import json
import os
import logging
from datetime import datetime, timedelta
from config import BASE_DIR

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self):
        self.memory_file = os.path.join(BASE_DIR, 'memory_words.json')
        self.memory_words = []
        self._load_memory()
    
    def _load_memory(self):
        """加载记忆单词"""
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    self.memory_words = json.load(f)
                logger.info(f"加载了 {len(self.memory_words)} 个记忆单词")
            else:
                self.memory_words = []
                logger.info("创建新的记忆单词文件")
        except Exception as e:
            logger.error(f"加载记忆单词失败: {e}")
            self.memory_words = []
    
    def _save_memory(self):
        """保存记忆单词到文件"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memory_words, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存记忆单词失败: {e}")
    
    def add_word(self, word, definition="", translation=""):
        """
        添加单词到记忆列表
        
        Args:
            word (str): 单词
            definition (str): 英文释义
            translation (str): 中文翻译
        """
        try:
            # 检查是否已存在
            for item in self.memory_words:
                if item['word'].lower() == word.lower():
                    logger.info(f"单词 '{word}' 已在记忆列表中")
                    return False
            
            memory_item = {
                'word': word,
                'definition': definition,
                'translation': translation,
                'added_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'review_count': 0,
                'last_reviewed': None,
                'next_review': datetime.now().strftime('%Y-%m-%d'),
                'mastery_level': 0  # 0-5, 0表示新单词，5表示已掌握
            }
            
            self.memory_words.append(memory_item)
            self._save_memory()
            logger.info(f"成功添加单词到记忆列表: {word}")
            return True
            
        except Exception as e:
            logger.error(f"添加单词到记忆列表失败: {e}")
            return False
    
    def remove_word(self, word):
        """从记忆列表中移除单词"""
        initial_count = len(self.memory_words)
        self.memory_words = [item for item in self.memory_words if item['word'].lower() != word.lower()]
        
        if len(self.memory_words) < initial_count:
            self._save_memory()
            logger.info(f"从记忆列表中移除单词: {word}")
            return True
        return False
    
    def get_words_for_review(self):
        """获取需要复习的单词"""
        today = datetime.now().strftime('%Y-%m-%d')
        return [item for item in self.memory_words if item['next_review'] <= today]
    
    def update_review(self, word, mastery_level):
        """
        更新单词复习状态
        
        Args:
            word (str): 单词
            mastery_level (int): 掌握程度 1-5
        """
        for item in self.memory_words:
            if item['word'].lower() == word.lower():
                item['review_count'] += 1
                item['last_reviewed'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                item['mastery_level'] = mastery_level
                
                # 根据掌握程度计算下次复习时间
                days = self._calculate_next_review_days(mastery_level)
                next_review = datetime.now() + timedelta(days=days)
                item['next_review'] = next_review.strftime('%Y-%m-%d')
                
                self._save_memory()
                logger.info(f"更新单词复习状态: {word}, 掌握程度: {mastery_level}")
                return True
        return False
    
    def _calculate_next_review_days(self, mastery_level):
        """根据掌握程度计算下次复习天数"""
        intervals = {
            1: 1,    # 不熟悉：1天后复习
            2: 3,    # 有点印象：3天后复习
            3: 7,    # 一般：7天后复习
            4: 14,   # 熟悉：14天后复习
            5: 30    # 掌握：30天后复习
        }
        return intervals.get(mastery_level, 1)
    
    def get_all_words(self):
        """获取所有记忆单词"""
        return self.memory_words
    
    def get_statistics(self):
        """获取记忆统计"""
        total_words = len(self.memory_words)
        words_for_review = len(self.get_words_for_review())
        
        mastery_levels = {0:0, 1:0, 2:0, 3:0, 4:0, 5:0}
        for item in self.memory_words:
            mastery_levels[item['mastery_level']] += 1
        
        return {
            'total_words': total_words,
            'words_for_review': words_for_review,
            'mastery_distribution': mastery_levels,
            'review_completion': (total_words - words_for_review) / total_words if total_words > 0 else 0
        }

# 创建全局记忆管理实例
memory_instance = None

def get_memory_manager():
    """获取记忆管理实例（单例模式）"""
    global memory_instance
    if memory_instance is None:
        memory_instance = MemoryManager()
    return memory_instance