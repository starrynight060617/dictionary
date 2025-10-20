# test_manager.py
import random
import logging
from database import get_database

logger = logging.getLogger(__name__)

class TestManager:
    def __init__(self):
        self.db = get_database()
        self.current_test = None
        self.current_question_index = 0
    
    def generate_test(self, word_count=10):
        """
        生成随机单词测试
        
        Args:
            word_count (int): 单词数量
            
        Returns:
            dict: 测试数据
        """
        try:
            if self.db.df is None or len(self.db.df) == 0:
                return None
            
            # 从数据库中随机选择单词
            if word_count > len(self.db.df):
                word_count = len(self.db.df)
            
            # 确保选择有效的单词（有中文翻译的）
            valid_words = self.db.df[
                (self.db.df['translation'].notna()) & 
                (self.db.df['translation'].str.strip() != '')
            ]
            
            if len(valid_words) < word_count:
                word_count = len(valid_words)
            
            selected_words = valid_words.sample(n=word_count)
            
            # 生成测试题目
            questions = []
            all_translations = valid_words['translation'].tolist()
            
            for _, word_data in selected_words.iterrows():
                question = self._generate_question(word_data, all_translations)
                questions.append(question)
            
            self.current_test = {
                'word_count': word_count,
                'questions': questions,
                'user_answers': [None] * word_count,
                'score': 0,
                'current_page': 0
            }
            
            self.current_question_index = 0
            logger.info(f"生成了包含 {word_count} 个单词的测试")
            return self.current_test
            
        except Exception as e:
            logger.error(f"生成测试失败: {e}")
            return None
    
    def _generate_question(self, correct_word_data, all_translations):
        """
        生成单个选择题
        
        Args:
            correct_word_data: 正确单词的数据
            all_translations: 所有可用的翻译列表
            
        Returns:
            dict: 题目数据
        """
        correct_word = correct_word_data['word']
        correct_translation = correct_word_data['translation']
        
        # 生成错误选项（从其他单词的翻译中随机选择）
        wrong_translations = [t for t in all_translations if t != correct_translation]
        wrong_choices = random.sample(wrong_translations, min(3, len(wrong_translations)))
        
        # 组合所有选项
        all_choices = wrong_choices + [correct_translation]
        random.shuffle(all_choices)
        
        # 找到正确选项的索引
        correct_index = all_choices.index(correct_translation)
        
        return {
            'word': correct_word,
            'phonetic': correct_word_data.get('phonetic', ''),
            'correct_translation': correct_translation,
            'choices': all_choices,
            'correct_index': correct_index,
            'user_answer': None,
            'is_correct': None
        }
    
    def submit_answer(self, question_index, answer_index):
        """
        提交答案
        
        Args:
            question_index (int): 题目索引
            answer_index (int): 答案索引
            
        Returns:
            bool: 是否正确
        """
        if not self.current_test or question_index >= len(self.current_test['questions']):
            return False
        
        question = self.current_test['questions'][question_index]
        question['user_answer'] = answer_index
        question['is_correct'] = (answer_index == question['correct_index'])
        
        self.current_test['user_answers'][question_index] = answer_index
        
        # 更新分数
        self.current_test['score'] = sum(
            1 for q in self.current_test['questions'] 
            if q.get('is_correct', False)
        )
        
        return question['is_correct']
    
    def get_current_question(self):
        """获取当前题目"""
        if not self.current_test:
            return None
        
        if self.current_question_index < len(self.current_test['questions']):
            return self.current_test['questions'][self.current_question_index]
        return None
    
    def next_question(self):
        """移动到下一题"""
        if self.current_test and self.current_question_index < len(self.current_test['questions']) - 1:
            self.current_question_index += 1
            return True
        return False
    
    def previous_question(self):
        """移动到上一题"""
        if self.current_test and self.current_question_index > 0:
            self.current_question_index -= 1
            return True
        return False
    
    def go_to_question(self, question_index):
        """跳转到指定题目"""
        if self.current_test and 0 <= question_index < len(self.current_test['questions']):
            self.current_question_index = question_index
            return True
        return False
    
    def get_test_result(self):
        """获取测试结果"""
        if not self.current_test:
            return None
        
        return {
            'total_questions': self.current_test['word_count'],
            'score': self.current_test['score'],
            'percentage': (self.current_test['score'] / self.current_test['word_count']) * 100,
            'questions': self.current_test['questions']
        }
    
    def reset_test(self):
        """重置测试"""
        self.current_test = None
        self.current_question_index = 0

# 创建全局测试管理实例
test_instance = None

def get_test_manager():
    """获取测试管理实例（单例模式）"""
    global test_instance
    if test_instance is None:
        test_instance = TestManager()
    return test_instance