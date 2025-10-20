# base_config.py
import os

# 项目路径配置 - 这些是固定的，不会引起循环导入
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "ECDICT-master")
CSV_FILE_PATH = os.path.join(DATA_DIR, "ecdict.csv")

# 数据库配置
DATABASE_CONFIG = {
    'csv_file_path': CSV_FILE_PATH,
    'encoding': 'utf-8'
}