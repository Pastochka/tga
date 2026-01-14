import os
import subprocess
import sys

def compile_to_exe():
    """Компилирует программу в EXE"""
    try:
        print("Установка PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        
        print("Компиляция в EXE...")
        cmd = [
            'pyinstaller',
            '--onefile',
            '--windowed',
            '--name=SystemDefender',
            'locker.py'
        ]
        
        subprocess.check_call(cmd)
        print("\nКомпиляция завершена!")
        print("EXE файл находится в папке 'dist'")
        
    except Exception as e:
        print(f"Ошибка компиляции: {e}")
    finally:
        input("Нажмите Enter для выхода...")

if __name__ == '__main__':
    compile_to_exe()