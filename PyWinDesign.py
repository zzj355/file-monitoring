import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import pygame
import threading
import os
import sys
import datetime
import subprocess
import json
import winreg
try:
    import pystray
    from PIL import Image, ImageDraw
    HAS_PYSTRAY = True
except ImportError:
    HAS_PYSTRAY = False

class FileCreatedHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
    
    def on_created(self, event):
        if not event.is_directory:
            self.callback(event.src_path)

class PyWinDesign:
    def __init__(self, 启动窗口):
        self.启动窗口 = 启动窗口
        
        # 获取程序所在目录
        if getattr(sys, 'frozen', False):
            self.程序目录 = os.path.dirname(sys.executable)
        else:
            self.程序目录 = os.path.dirname(os.path.abspath(__file__))
        
        self.启动窗口.title('文件监控')
        self.启动窗口.resizable(width=False, height=False)
        screenwidth = self.启动窗口.winfo_screenwidth()
        screenheight = self.启动窗口.winfo_screenheight()
        size = '%dx%d+%d+%d' % (593, 370, (screenwidth - 593) / 2, (screenheight - 370) / 2)
        self.启动窗口.geometry(size)
        
        # 设置程序图标
        icon_path = self.获取图标路径()
        if icon_path and os.path.exists(icon_path):
            try:
                self.启动窗口.iconbitmap(icon_path)
            except Exception as e:
                print(f'设置图标失败: {e}')
        
        self.监控路径 = ''
        self.声音文件路径 = ''
        self.observer = None
        self.is_monitoring = False
        
        self.config_file = os.path.join(self.程序目录, 'file_monitor_config.json')
        pygame.mixer.init()
        
        # 获取程序所在目录
        if getattr(sys, 'frozen', False):
            self.程序目录 = os.path.dirname(sys.executable)
        else:
            self.程序目录 = os.path.dirname(os.path.abspath(__file__))
        
        self.config_file = os.path.join(self.程序目录, 'file_monitor_config.json')
        pygame.mixer.init()
        
        # 设置程序图标（需要在获取程序目录之后）
        icon_path = self.获取图标路径()
        if icon_path and os.path.exists(icon_path):
            try:
                self.启动窗口.iconbitmap(icon_path)
            except Exception as e:
                print(f'设置图标失败: {e}')
        
        self.编辑框1 = tk.Text(self.启动窗口,wrap=tk.NONE)
        self.编辑框1.bind('<Button-1>', lambda e: self.编辑框1_被鼠标左键单击())
        self.编辑框1.insert(tk.END,'')
        self.编辑框1.place(x=93,y=20,width=380,height=25)
        
        self.标签1_标题 = tk.StringVar()
        self.标签1_标题.set('浏览文件')
        self.标签1 = tk.Label(self.启动窗口,textvariable=self.标签1_标题)
        self.标签1.place(x=23,y=22,width=64,height=20)
        
        self.按钮1_标题 = tk.StringVar()
        self.按钮1_标题.set('浏览文件')
        self.按钮1 = tk.Button(self.启动窗口,textvariable=self.按钮1_标题,command=self.按钮1_被鼠标左键单击)
        self.按钮1.place(x=480,y=20,width=100,height=28)
        
        self.标签2_标题 = tk.StringVar()
        self.标签2_标题.set('选择声音')
        self.标签2 = tk.Label(self.启动窗口,textvariable=self.标签2_标题)
        self.标签2.place(x=23,y=62,width=64,height=27)
        
        self.编辑框2 = tk.Text(self.启动窗口,wrap=tk.NONE)
        self.编辑框2.bind('<Button-1>', lambda e: self.编辑框2_被鼠标左键单击())
        self.编辑框2.insert(tk.END,'')
        self.编辑框2.place(x=93,y=60,width=380,height=25)
        
        self.按钮2_标题 = tk.StringVar()
        self.按钮2_标题.set('选择声音文件')
        self.按钮2 = tk.Button(self.启动窗口,textvariable=self.按钮2_标题,command=self.按钮2_被鼠标左键单击)
        self.按钮2.place(x=480,y=60,width=100,height=28)
        
        self.按钮3_标题 = tk.StringVar()
        self.按钮3_标题.set('开始监控')
        self.按钮3 = tk.Button(self.启动窗口,textvariable=self.按钮3_标题,command=self.按钮3_被鼠标左键单击)
        self.按钮3.place(x=93,y=105,width=382,height=32)
        
        self.编辑框3_滚动条_纵 = tk.Scrollbar(self.启动窗口)
        self.编辑框3_滚动条_纵.place(x=560,y=168,width=18,height=193)
        self.编辑框3 = tk.Text(self.启动窗口,yscrollcommand=self.编辑框3_滚动条_纵.set,wrap=tk.WORD, font=('Microsoft YaHei UI', 9))
        self.编辑框3.tag_config('link', foreground='blue', underline=1)
        self.编辑框3.tag_config('normal', foreground='black')
        self.编辑框3.bind('<Button-1>', self.编辑框3_点击)
        self.编辑框3_滚动条_纵.config(command=self.编辑框3.yview)
        self.编辑框3.insert(tk.END,'')
        self.编辑框3.place(x=19,y=168,width=541,height=193)
        
        self.标签3_标题 = tk.StringVar()
        self.标签3_标题.set('日志文件: 点下面的链接可直接打开')
        self.标签3 = tk.Label(self.启动窗口,textvariable=self.标签3_标题,anchor=tk.W)
        self.标签3.place(x=25,y=145,width=260,height=20)
        
        # 监听窗口最小化事件
        self.启动窗口.protocol('WM_DELETE_WINDOW', self.窗口关闭)
        self.启动窗口.bind('<Unmap>', self.窗口最小化)
        
        # 在界面创建完成后加载配置
        self.加载配置()
        self.设置托盘()
        self.运行保护()
        
        # 自动开始监控
        if self.监控路径 and self.声音文件路径:
            self.启动窗口.after(1000, self.自动开始监控)
        
        # 启动后自动最小化到托盘
        self.启动窗口.after(500, self.自动最小化)
    
    def 获取图标路径(self):
        """获取图标文件路径"""
        # 如果是打包后的程序,从临时目录获取
        if getattr(sys, 'frozen', False):
            # PyInstaller打包后的临时目录路径
            possible_paths = [
                os.path.join(sys._MEIPASS, '监控.ico'),
                os.path.join(self.程序目录, '监控.ico'),
            ]
        else:
            # 开发环境下的路径
            possible_paths = [
                os.path.join(os.path.dirname(os.path.abspath(__file__)), '监控.ico'),
                os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico'),
                'd:\\桌面\\监控.ico',
                os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop', '监控.ico'),
                os.path.join(self.程序目录, '监控.ico')
            ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None
    
    def 创建托盘图标(self):
        """使用外部图标文件创建托盘图标"""
        icon_path = self.获取图标路径()
        if icon_path and os.path.exists(icon_path):
            try:
                return Image.open(icon_path)
            except Exception as e:
                print(f'加载托盘图标失败: {e}')
        
        # 如果找不到图标文件,创建一个简单的图标
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(image)
        # 画一个简单的文件夹图标
        draw.rectangle([10, 20, 54, 50], outline='blue', width=3)
        draw.rectangle([10, 20, 30, 30], fill='blue', outline='blue')
        return image
    
    def 设置托盘(self):
        if HAS_PYSTRAY:
            icon = self.创建托盘图标()
            menu = pystray.Menu(
                pystray.MenuItem('显示界面', self.显示窗口),
                pystray.MenuItem('退出程序', self.退出程序)
            )
            self.tray_icon = pystray.Icon('file_monitor', icon, '文件监控', menu)
            
            # 在新线程中运行托盘
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
    
    def 显示窗口(self, icon=None, item=None):
        self.启动窗口.deiconify()
        self.启动窗口.state('normal')
    
    def 窗口最小化(self, event):
        if self.启动窗口.state() == 'iconic':
            self.启动窗口.withdraw()
    
    def 窗口关闭(self):
        # 关闭窗口时最小化到托盘,而不是退出
        self.启动窗口.withdraw()
    
    def 退出程序(self, icon=None, item=None):
        if self.is_monitoring:
            self.停止监控()
        if HAS_PYSTRAY:
            self.tray_icon.stop()
        self.启动窗口.quit()
        self.启动窗口.destroy()
    
    def 自动开始监控(self):
        if self.监控路径 and self.声音文件路径 and not self.is_monitoring:
            self.开始监控()
            self.按钮3_标题.set('停止监控')
            self.is_monitoring = True
            log_text = '程序启动,自动开始监控\n'
            self.编辑框3.insert(tk.END, log_text)
    
    def 自动最小化(self):
        """程序启动后自动最小化到托盘"""
        self.启动窗口.withdraw()
    
    def 运行保护(self):
        """运行保护机制,确保程序不会被异常退出"""
        def 保护线程():
            while True:
                try:
                    # 定期检查主窗口状态
                    if not self.is_monitoring and self.监控路径 and self.声音文件路径:
                        # 如果监控意外停止,尝试恢复
                        self.启动窗口.after(0, self.自动开始监控)
                    threading.Event().wait(10)  # 每10秒检查一次
                except:
                    pass
        
        threading.Thread(target=保护线程, daemon=True).start()
    
    def 编辑框1_被鼠标左键单击(self):
        pass
        
    def 按钮1_被鼠标左键单击(self):
        folder_path = filedialog.askdirectory(title='选择要监控的文件夹')
        if folder_path:
            self.监控路径 = folder_path
            self.编辑框1.delete(1.0, tk.END)
            self.编辑框1.insert(tk.END, folder_path)
            self.保存配置()
        
    def 编辑框2_被鼠标左键单击(self):
        pass
        
    def 按钮2_被鼠标左键单击(self):
        sound_file = filedialog.askopenfilename(
            title='选择声音文件',
            filetypes=[
                ('声音文件', '*.wav *.mp3 *.ogg *.flac'),
                ('所有文件', '*.*')
            ]
        )
        if sound_file:
            self.声音文件路径 = sound_file
            self.编辑框2.delete(1.0, tk.END)
            self.编辑框2.insert(tk.END, sound_file)
            self.保存配置()
            
    def 播放声音(self):
        if self.声音文件路径 and os.path.exists(self.声音文件路径):
            try:
                pygame.mixer.music.load(self.声音文件路径)
                pygame.mixer.music.play()
            except Exception as e:
                print(f'播放声音失败: {e}')
    
    def 文件创建回调(self, file_path):
        # 过滤系统文件和临时文件
        filename = os.path.basename(file_path)
        file_ext = os.path.splitext(filename)[1].lower()
        
        # 过滤Thumbs.db
        if 'Thumbs.db' in file_path or filename == 'Thumbs.db':
            return
        # 过滤Office临时文件(~$开头)
        if filename.startswith('~$'):
            return
        # 过滤临时文件、备份文件、日志文件
        if file_ext in ['.tmp', '.bak', '.log']:
            return
        
        def update_gui():
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            # 统一使用反斜杠
            file_path_normalized = file_path.replace('/', '\\')
            start_idx = self.编辑框3.index(tk.END)
            log_text = f'[{timestamp}] 新增文件: '
            self.编辑框3.insert(tk.END, log_text, 'normal')
            file_start_idx = self.编辑框3.index(tk.END)
            self.编辑框3.insert(tk.END, file_path_normalized, 'link')
            file_end_idx = self.编辑框3.index(tk.END)
            self.编辑框3.insert(tk.END, '\n', 'normal')
            self.编辑框3.see(tk.END)
        
        self.启动窗口.after(0, update_gui)
        self.播放声音()
    
    def 编辑框3_点击(self, event):
        index = self.编辑框3.index(f'@{event.x},{event.y}')
        line = index.split('.')[0]
        line_start = f'{line}.0'
        line_end = f'{line}.end'
        line_text = self.编辑框3.get(line_start, line_end)
        
        if '新增文件:' in line_text:
            file_path = line_text.split('新增文件:')[-1].strip()
            if os.path.exists(file_path):
                try:
                    os.startfile(file_path)
                except:
                    try:
                        subprocess.run(['explorer', '/select,', file_path])
                    except Exception as e:
                        messagebox.showerror('错误', f'无法打开文件: {e}')
    
    def 按钮3_被鼠标左键单击(self):
        if not self.监控路径:
            messagebox.showwarning('警告', '请先选择要监控的文件夹')
            return
            
        if not self.声音文件路径:
            messagebox.showwarning('警告', '请先选择声音文件')
            return
            
        if self.is_monitoring:
            self.停止监控()
            self.按钮3_标题.set('开始监控')
            self.is_monitoring = False
        else:
            self.开始监控()
            self.按钮3_标题.set('停止监控')
            self.is_monitoring = True
    
    def 开始监控(self):
        event_handler = FileCreatedHandler(self.文件创建回调)
        self.observer = Observer()
        self.observer.schedule(event_handler, self.监控路径, recursive=True)
        self.observer.start()
        log_text = f'开始监控文件夹: {self.监控路径}\n'
        self.编辑框3.insert(tk.END, log_text)
        
    def 停止监控(self):
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None
        log_text = '已停止监控\n'
        self.编辑框3.insert(tk.END, log_text)
    
    def 保存配置(self):
        """将配置保存到注册表"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\FileMonitor', 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key, '监控路径', 0, winreg.REG_SZ, self.监控路径)
            winreg.SetValueEx(key, '声音文件路径', 0, winreg.REG_SZ, self.声音文件路径)
            winreg.CloseKey(key)
        except FileNotFoundError:
            try:
                key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r'Software\FileMonitor')
                winreg.SetValueEx(key, '监控路径', 0, winreg.REG_SZ, self.监控路径)
                winreg.SetValueEx(key, '声音文件路径', 0, winreg.REG_SZ, self.声音文件路径)
                winreg.CloseKey(key)
            except Exception as e:
                print(f'保存配置失败: {e}')
        except Exception as e:
            print(f'保存配置失败: {e}')
    
    def 加载配置(self):
        """从注册表加载配置"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\FileMonitor', 0, winreg.KEY_READ)
            self.监控路径 = winreg.QueryValueEx(key, '监控路径')[0]
            self.声音文件路径 = winreg.QueryValueEx(key, '声音文件路径')[0]
            winreg.CloseKey(key)
            
            if self.监控路径:
                self.编辑框1.delete(1.0, tk.END)
                self.编辑框1.insert(tk.END, self.监控路径)
            
            if self.声音文件路径:
                self.编辑框2.delete(1.0, tk.END)
                self.编辑框2.insert(tk.END, self.声音文件路径)
        except FileNotFoundError:
            print('未找到注册表配置')
        except Exception as e:
            print(f'加载配置失败: {e}')
        
if __name__ == '__main__':
    root = tk.Tk()
    app = PyWinDesign(root)
    root.mainloop()
