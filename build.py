# build.py
import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_exe():
    """构建exe文件"""
    
    # 项目根目录
    project_dir = Path(__file__).parent
    icon_path = project_dir / "pic.jpg"
    
    # 检查图标文件是否存在
    if not icon_path.exists():
        print(f"错误: 图标文件 {icon_path} 不存在!")
        print("请将 pic.jpg 放在项目根目录下")
        return False
    
    # PyInstaller命令参数
    pyinstaller_args = [
        "pyinstaller",
        "--name=英汉词典",  # exe文件名
        "--onefile",  # 打包成单个exe文件
        "--windowed",  # 窗口程序（不显示控制台）
        f"--icon={icon_path}",  # 设置图标
        "--add-data=ECDICT-master;ECDICT-master",  # 包含数据文件
        "--hidden-import=pandas",
        "--hidden-import=tkinter",
        "--hidden-import=json",
        "--hidden-import=logging",
        "--hidden-import=os",
        "--hidden-import=sys",
        "--clean",  # 清理临时文件
        "main.py"
    ]
    
    try:
        print("开始打包...")
        print(f"图标文件: {icon_path}")
        print(f"工作目录: {project_dir}")
        
        # 执行打包命令
        result = subprocess.run(pyinstaller_args, check=True, capture_output=True, text=True)
        print("打包成功完成!")
        
        # 显示输出信息
        if result.stdout:
            print("输出信息:", result.stdout)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"打包失败: {e}")
        if e.stderr:
            print("错误信息:", e.stderr)
        return False
    except FileNotFoundError:
        print("错误: 未找到PyInstaller，请先安装: pip install pyinstaller")
        return False

def create_requirements():
    """创建requirements.txt文件"""
    requirements = [
        "pandas>=1.3.0",
        "pyinstaller>=5.0.0"
    ]
    
    with open("requirements.txt", "w", encoding="utf-8") as f:
        for req in requirements:
            f.write(req + "\n")
    
    print("已创建 requirements.txt")

if __name__ == "__main__":
    print("=== 英汉词典打包工具 ===")
    
    # 创建requirements.txt
    create_requirements()
    
    # 执行打包
    if build_exe():
        print("\n打包完成!")
        print("生成的exe文件在: dist/英汉词典.exe")
        print("\n注意事项:")
        print("1. 首次运行可能会稍慢")
        print("2. 确保pic.jpg文件在exe同目录下（如果使用外部图标）")
        print("3. 所有数据文件已打包到exe中")
    else:
        print("\n打包失败，请检查错误信息")