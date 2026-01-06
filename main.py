# main_gui.py
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, font
import subprocess
import sys
import os
import threading
from add_data import main as add_data
from train import train as train_model
from test import test as test_model


class SignLanguageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("手势识别系统 v1.0")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')

        # 设置图标
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass

        # 创建主框架
        self.setup_ui()

    def setup_ui(self):
        toolbar_frame = tk.Frame(self.root, bg='#2c3e50', height=50)
        toolbar_frame.pack(fill=tk.X, padx=20, pady=10)
        toolbar_frame.pack_propagate(False)

        # 垃圾桶按钮（右上角）
        self.trash_btn = tk.Button(
            toolbar_frame,
            text="🗑️ 管理数据",
            command=self.show_management_dialog,
            bg='#e67e22',
            fg='white',
            activebackground='#d35400',
            font=('微软雅黑', 10),
            width=12,
            height=1
        )
        self.trash_btn.pack(side=tk.RIGHT)
        # 标题
        title_font = font.Font(family="微软雅黑", size=24, weight="bold")
        title_label = tk.Label(
            self.root,
            text="手势识别系统",
            font=title_font,
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        title_label.pack(pady=30)

        # 创建按钮框架
        button_frame = tk.Frame(self.root, bg='#2c3e50')
        button_frame.pack(expand=True)

        # 按钮样式
        button_style = {
            'font': ('微软雅黑', 16),
            'width': 20,
            'height': 2,
            'relief': 'raised',
            'bd': 3
        }

        # 1. 追加数据按钮
        self.data_btn = tk.Button(
            button_frame,
            text="📁 追加数据",
            command=self.run_data_collection,
            bg='#3498db',
            fg='white',
            activebackground='#2980b9',
            **button_style
        )
        self.data_btn.pack(pady=10)

        # 2. 训练模型按钮
        self.train_btn = tk.Button(
            button_frame,
            text="🧠 训练模型",
            command=self.run_model_training,
            bg='#2ecc71',
            fg='white',
            activebackground='#27ae60',
            **button_style
        )
        self.train_btn.pack(pady=10)

        # 3. 测试模型按钮
        self.test_btn = tk.Button(
            button_frame,
            text="🎯 测试模型",
            command=self.run_model_testing,
            bg='#e74c3c',
            fg='white',
            activebackground='#c0392b',
            **button_style
        )
        self.test_btn.pack(pady=10)

        # 4. 退出按钮
        self.exit_btn = tk.Button(
            button_frame,
            text="❌ 退出系统",
            command=self.root.quit,
            bg='#95a5a6',
            fg='white',
            activebackground='#7f8c8d',
            **button_style
        )
        self.exit_btn.pack(pady=10)

        # 状态栏
        self.status_frame = tk.Frame(self.root, bg='#34495e', height=50)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_frame.pack_propagate(False)

        self.status_label = tk.Label(
            self.status_frame,
            text="就绪",
            bg='#34495e',
            fg='#ecf0f1',
            font=('微软雅黑', 12)
        )
        self.status_label.pack(side=tk.LEFT, padx=20)

        # 进度条
        self.progress = ttk.Progressbar(
            self.status_frame,
            mode='indeterminate',
            length=200
        )
        self.progress.pack(side=tk.RIGHT, padx=20)

    def show_management_dialog(self):
        """显示数据管理对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("数据管理")
        dialog.geometry("600x500")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        # 居中显示
        self.center_window(dialog)

        # 创建选项卡
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 模型管理标签页
        model_frame = ttk.Frame(notebook)
        notebook.add(model_frame, text="模型管理")

        # 数据管理标签页
        data_frame = ttk.Frame(notebook)
        notebook.add(data_frame, text="数据管理")

        # 设置模型管理页面
        self.setup_model_management(model_frame)

        # 设置数据管理页面
        self.setup_data_management(data_frame)

    def setup_model_management(self, parent):
        """设置模型管理界面"""
        # 标题
        title_label = tk.Label(parent, text="模型文件管理",
                               font=('微软雅黑', 14, 'bold'))
        title_label.pack(pady=10)

        # 刷新按钮
        refresh_frame = tk.Frame(parent)
        refresh_frame.pack(fill=tk.X, padx=20, pady=5)

        tk.Button(refresh_frame, text="🔄 刷新列表",
                  command=lambda: self.refresh_model_list(model_listbox, status_label),
                  font=('微软雅黑', 9)).pack(side=tk.RIGHT)

        # 状态标签
        status_label = tk.Label(parent, text="", font=('微软雅黑', 9), fg="gray")
        status_label.pack(anchor='w', padx=20, pady=(0, 5))

        # 模型列表框架
        list_frame = tk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # 列表框和滚动条
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        model_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.EXTENDED,
            font=('微软雅黑', 10),
            height=8
        )
        model_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=model_listbox.yview)

        # 按钮框架
        button_frame = tk.Frame(parent)
        button_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Button(button_frame, text="🗑️ 删除选中模型",
                  command=lambda: self.delete_selected_models(model_listbox, status_label),
                  bg='#e74c3c', fg='white', font=('微软雅黑', 10)).pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="📊 查看模型信息",
                  command=lambda: self.show_model_info(model_listbox),
                  bg='#3498db', fg='white', font=('微软雅黑', 10)).pack(side=tk.LEFT, padx=5)

        # 初始加载模型列表
        self.refresh_model_list(model_listbox, status_label)

    def setup_data_management(self, parent):
        """设置数据管理界面"""
        # 标题
        title_label = tk.Label(parent, text="数据集管理",
                               font=('微软雅黑', 14, 'bold'))
        title_label.pack(pady=10)

        # 刷新按钮
        refresh_frame = tk.Frame(parent)
        refresh_frame.pack(fill=tk.X, padx=20, pady=5)

        tk.Button(refresh_frame, text="🔄 刷新列表",
                  command=lambda: self.refresh_data_list(data_listbox, data_status_label),
                  font=('微软雅黑', 9)).pack(side=tk.RIGHT)

        # 状态标签
        data_status_label = tk.Label(parent, text="", font=('微软雅黑', 9), fg="gray")
        data_status_label.pack(anchor='w', padx=20, pady=(0, 5))

        # 数据列表框架
        list_frame = tk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # 列表框和滚动条
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        data_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.EXTENDED,
            font=('微软雅黑', 10),
            height=8
        )
        data_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=data_listbox.yview)

        # 按钮框架
        button_frame = tk.Frame(parent)
        button_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Button(button_frame, text="🗑️ 删除选中数据",
                  command=lambda: self.delete_selected_data(data_listbox, data_status_label),
                  bg='#e74c3c', fg='white', font=('微软雅黑', 10)).pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="📁 打开数据目录",
                  command=self.open_data_directory,
                  bg='#2ecc71', fg='white', font=('微软雅黑', 10)).pack(side=tk.LEFT, padx=5)

        # 初始加载数据列表
        self.refresh_data_list(data_listbox, data_status_label)

    def refresh_model_list(self, listbox, status_label):
        """刷新模型列表"""
        listbox.delete(0, tk.END)
        model_dir = "models"

        if not os.path.exists(model_dir):
            os.makedirs(model_dir, exist_ok=True)
            status_label.config(text="模型目录不存在，已自动创建")
            return

        model_files = []
        for file in os.listdir(model_dir):
            if file.endswith(('.h5', '.hdf5')):
                model_files.append(file)

        model_files.sort()

        if not model_files:
            listbox.insert(tk.END, "未找到模型文件")
            status_label.config(text="模型目录为空")
        else:
            for model_file in model_files:
                file_path = os.path.join(model_dir, model_file)
                file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
                display_text = f"{model_file} ({file_size:.2f} MB)"
                listbox.insert(tk.END, display_text)
                # 存储文件名到额外的属性中
                if not hasattr(listbox, 'file_names'):
                    listbox.file_names = []
                listbox.file_names.append(model_file)

            status_label.config(text=f"找到 {len(model_files)} 个模型文件")

    def refresh_data_list(self, listbox, status_label):
        """刷新数据列表"""
        listbox.delete(0, tk.END)
        data_dir = "手势数据集"

        if not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)
            status_label.config(text="数据目录不存在，已自动创建")
            return

        data_folders = []
        for item in os.listdir(data_dir):
            item_path = os.path.join(data_dir, item)
            if os.path.isdir(item_path):
                data_folders.append(item)

        data_folders.sort()

        if not data_folders:
            listbox.insert(tk.END, "未找到数据集文件夹")
            status_label.config(text="数据目录为空")
        else:
            for folder in data_folders:
                folder_path = os.path.join(data_dir, folder)
                # 计算文件夹大小
                total_size = 0
                sequence_count = 0

                if os.path.exists(folder_path):
                    for root, dirs, files in os.walk(folder_path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            total_size += os.path.getsize(file_path)
                        # 统计序列数量
                        sequence_count = len([d for d in os.listdir(folder_path)
                                              if os.path.isdir(os.path.join(folder_path, d))])

                folder_size_mb = total_size / (1024 * 1024)
                display_text = f"{folder} (序列: {sequence_count}, 大小: {folder_size_mb:.2f} MB)"
                listbox.insert(tk.END, display_text)
                # 存储文件夹名到额外的属性中
                if not hasattr(listbox, 'folder_names'):
                    listbox.folder_names = []
                listbox.folder_names.append(folder)

            status_label.config(text=f"找到 {len(data_folders)} 个数据集")

    def delete_selected_models(self, listbox, status_label):
        """删除选中的模型文件"""
        selections = listbox.curselection()
        if not selections:
            messagebox.showwarning("警告", "请选择要删除的模型文件")
            return

        selected_files = []
        for index in selections:
            if hasattr(listbox, 'file_names') and index < len(listbox.file_names):
                selected_files.append(listbox.file_names[index])

        if not selected_files:
            messagebox.showerror("错误", "无法获取选中的文件信息")
            return

        # 确认删除
        file_list = "\n".join(selected_files)
        confirm = messagebox.askyesno(
            "确认删除",
            f"确定要删除以下模型文件吗？此操作不可恢复！\n\n{file_list}"
        )

        if confirm:
            deleted_count = 0
            model_dir = "models"

            for filename in selected_files:
                file_path = os.path.join(model_dir, filename)
                try:
                    os.remove(file_path)
                    deleted_count += 1
                except Exception as e:
                    messagebox.showerror("错误", f"删除文件失败: {filename}\n{str(e)}")

            # 刷新列表
            self.refresh_model_list(listbox, status_label)
            messagebox.showinfo("完成", f"成功删除 {deleted_count} 个模型文件")

    def delete_selected_data(self, listbox, status_label):
        """删除选中的数据文件夹"""
        selections = listbox.curselection()
        if not selections:
            messagebox.showwarning("警告", "请选择要删除的数据集")
            return

        selected_folders = []
        for index in selections:
            if hasattr(listbox, 'folder_names') and index < len(listbox.folder_names):
                selected_folders.append(listbox.folder_names[index])

        if not selected_folders:
            messagebox.showerror("错误", "无法获取选中的文件夹信息")
            return

        # 确认删除
        folder_list = "\n".join(selected_folders)
        confirm = messagebox.askyesno(
            "确认删除",
            f"确定要删除以下数据集吗？此操作不可恢复！\n\n{folder_list}"
        )

        if confirm:
            deleted_count = 0
            data_dir = "手势数据集"

            for folder in selected_folders:
                folder_path = os.path.join(data_dir, folder)
                try:
                    shutil.rmtree(folder_path)
                    deleted_count += 1
                except Exception as e:
                    messagebox.showerror("错误", f"删除文件夹失败: {folder}\n{str(e)}")

            # 刷新列表
            self.refresh_data_list(listbox, status_label)
            messagebox.showinfo("完成", f"成功删除 {deleted_count} 个数据集")

    def show_model_info(self, listbox):
        """显示模型详细信息"""
        selections = listbox.curselection()
        if not selections or len(selections) != 1:
            messagebox.showwarning("警告", "请选择一个模型文件查看详细信息")
            return

        index = selections[0]
        if not hasattr(listbox, 'file_names') or index >= len(listbox.file_names):
            messagebox.showerror("错误", "无法获取文件信息")
            return

        filename = listbox.file_names[index]
        file_path = os.path.join("models", filename)

        if not os.path.exists(file_path):
            messagebox.showerror("错误", "模型文件不存在")
            return

        # 获取文件信息
        file_size = os.path.getsize(file_path)
        modified_time = os.path.getmtime(file_path)
        from datetime import datetime
        modified_str = datetime.fromtimestamp(modified_time).strftime('%Y-%m-%d %H:%M:%S')

        info_text = f"""
模型文件信息:
文件名: {filename}
文件大小: {file_size / (1024 * 1024):.2f} MB
修改时间: {modified_str}
文件路径: {file_path}
        """

        messagebox.showinfo("模型信息", info_text)

    def open_data_directory(self):
        """打开数据目录"""
        data_dir = "手势数据集"
        if not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)

        try:
            if sys.platform == "win32":
                os.startfile(data_dir)
            elif sys.platform == "darwin":  # macOS
                subprocess.run(["open", data_dir])
            else:  # Linux
                subprocess.run(["xdg-open", data_dir])
        except Exception as e:
            messagebox.showerror("错误", f"无法打开目录: {str(e)}")

    def center_window(self, window):
        """将窗口居中显示"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'+{x}+{y}')

    def update_status(self, message, is_working=False):
        """更新状态栏"""
        self.status_label.config(text=message)
        if is_working:
            self.progress.start(10)
        else:
            self.progress.stop()
        self.root.update()
    def run_data_collection(self):
        """运行数据采集模块"""
        self.update_status("正在启动数据采集...", True)
        self.data_btn.config(state='disabled')
        actions, sequence = self.getdata_show_input()
        if actions and sequence is not None:
            try:
                result=add_data(actions, sequence)
                if result == 1:
                    self.root.after(0, lambda: messagebox.showinfo("完成", "数据采集完成！"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("错误", f"启动数据采集失败:\n{str(e)}"))
            finally:
                # 使用after方法在GUI线程中恢复按钮状态
                self.root.after(0, self._restore_ui_state)
        else:
            self.root.after(0, self._restore_ui_state)

    def getdata_show_input(self):
        """显示输入对话框"""
        dialog = tk.Toplevel(self.root)
        # 简单居中方法
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - dialog.winfo_reqwidth()) // 2-125
        y = (dialog.winfo_screenheight() - dialog.winfo_reqheight()) // 2-125
        dialog.geometry(f"+{x}+{y}")
        dialog.title("数据采集设置")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.transient(self.root)  # 设置为主窗口的子窗口
        dialog.grab_set()  # 模态对话框

        # 结果变量
        result = [None, None]

        def on_ok():
            # 获取输入的动作列表
            actions_text = actions_entry.get().strip()
            if not actions_text:
                messagebox.showerror("错误", "请输入动作名称！", parent=dialog)
                return

            actions_list = [action.strip() for action in actions_text.split(',') if action.strip()]

            # 获取序列长度
            try:
                sequence_value = int(sequence_entry.get())
                if sequence_value <= 0:
                    messagebox.showerror("错误", "序列长度必须是正整数！", parent=dialog)
                    return
            except ValueError:
                messagebox.showerror("错误", "请输入有效的整数序列长度！", parent=dialog)
                return

            result[0] = actions_list
            result[1] = sequence_value
            dialog.destroy()

        def on_cancel():
            result[0] = None
            result[1] = None
            dialog.destroy()

        # 动作列表输入
        tk.Label(dialog, text="动作列表（用英文逗号分隔）:").pack(pady=(20, 5))
        actions_entry = tk.Entry(dialog, width=50)
        actions_entry.pack(pady=(0, 10))
        actions_entry.insert(0, "Hello,Thank you,Please")  # 默认示例

        # 序列长度输入
        tk.Label(dialog, text="序列长度:").pack(pady=(10, 5))
        sequence_entry = tk.Entry(dialog, width=20)
        sequence_entry.pack(pady=(0, 10))
        sequence_entry.insert(0, "30")  # 默认值

        # 说明文本
        tk.Label(dialog, text="例如: Hello,Thank you,Please\n每个动作将被采集30个序列",
                 justify=tk.LEFT, fg="gray").pack(pady=(10, 20))

        # 按钮框架
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)

        tk.Button(button_frame, text="确定", command=on_ok, width=15, bg="#4CAF50", fg="white").pack(side=tk.LEFT,
                                                                                                         padx=10)
        tk.Button(button_frame, text="取消", command=on_cancel, width=15, bg="#f44336", fg="white").pack(side=tk.LEFT,
                                                                                                         padx=10)

        # 等待对话框关闭
        self.root.wait_window(dialog)

        return result[0], result[1]

    def _restore_ui_state(self):
        """恢复UI状态"""
        self.data_btn.config(state='normal')
        self.test_btn.config(state='normal')
        self.train_btn.config(state='normal')
        self.update_status("就绪", False)

    def run_model_training(self):
        """运行模型训练（带进度显示）"""
        self.update_status("正在启动模型训练...", True)
        self.train_btn.config(state='disabled')

        epoch, batch_size, lr, model_name = self.train_show_input()

        if epoch and batch_size and lr and model_name:
            # 创建进度窗口
            self._create_training_progress_window()

            # 在新线程中运行训练
            thread = threading.Thread(
                target=self._train_model_thread,
                args=(epoch, batch_size, lr, model_name)
            )
            thread.daemon = True
            thread.start()
        else:
            self._restore_ui_state()

    def _create_training_progress_window(self):
        """创建训练进度窗口"""
        self.progress_window = tk.Toplevel(self.root)
        self.progress_window.title("模型训练进度")
        self.progress_window.geometry("500x500")
        self.progress_window.transient(self.root)
        self.progress_window.grab_set()

        # 标题
        title_label = tk.Label(self.progress_window, text="🚀 模型训练中...",
                               font=('微软雅黑', 16, 'bold'))
        title_label.pack(pady=10)

        # 进度信息
        self.epoch_label = tk.Label(self.progress_window, text="准备开始训练...",
                                    font=('微软雅黑', 12))
        self.epoch_label.pack(pady=5)

        self.loss_label = tk.Label(self.progress_window, text="", font=('微软雅黑', 10))
        self.loss_label.pack(pady=2)

        # 进度条
        self.progress_bar = ttk.Progressbar(self.progress_window, mode='determinate',
                                            length=400)
        self.progress_bar.pack(pady=10)

        # 进度百分比
        self.progress_label = tk.Label(self.progress_window, text="0%",
                                       font=('微软雅黑', 12, 'bold'))
        self.progress_label.pack()

        # 详细输出文本框
        output_frame = tk.Frame(self.progress_window)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        output_label = tk.Label(output_frame, text="训练日志:", font=('微软雅黑', 10))
        output_label.pack(anchor='w')

        self.output_text = tk.Text(output_frame, height=8, width=60)
        scrollbar = tk.Scrollbar(output_frame, command=self.output_text.yview)
        self.output_text.config(yscrollcommand=scrollbar.set)

        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 取消按钮
        self.cancel_btn = tk.Button(self.progress_window, text="取消训练",
                                    command=self._cancel_training,
                                    bg='#e74c3c', fg='white')
        self.cancel_btn.pack(pady=10)

        self.training_cancelled = False

    def _train_model_thread(self, epoch, batch_size, lr, model_name):
        """在后台线程中训练模型"""
        try:
            def progress_callback(current_epoch, total_epochs, progress, logs):
                """进度回调函数"""
                if self.training_cancelled:
                    return

                # 使用after方法在GUI线程中更新界面
                self.root.after(0, self._update_progress,
                                current_epoch, total_epochs, progress, logs)

            # 调用训练函数
            train_loss, train_acc, test_loss, test_acc, history = train_model(
                epoch, batch_size, lr, model_name, progress_callback
            )

            if not self.training_cancelled:
                self.root.after(0, self._training_completed,
                                train_loss, train_acc, test_loss, test_acc, model_name)

        except Exception as e:
            if not self.training_cancelled:
                self.root.after(0, self._training_failed, str(e))

    def _update_progress(self, current_epoch, total_epochs, progress, logs):
        """更新进度显示"""
        if not hasattr(self, 'progress_window') or not self.progress_window.winfo_exists():
            return

        # 更新进度条
        self.progress_bar['value'] = progress
        self.progress_label.config(text=f"{progress:.1f}%")

        # 更新epoch信息
        self.epoch_label.config(text=f"Epoch {current_epoch}/{total_epochs}")

        # 更新损失信息
        if logs:
            loss_info = f"训练损失: {logs.get('loss', 'N/A'):.4f} | "
            loss_info += f"验证损失: {logs.get('val_loss', 'N/A'):.4f} | "
            loss_info += f"准确率: {logs.get('categorical_accuracy', 'N/A'):.2%}"
            self.loss_label.config(text=loss_info)

            # 添加日志到文本框
            log_entry = f"Epoch {current_epoch}/{total_epochs} - "
            log_entry += f"loss: {logs.get('loss', 'N/A'):.4f}, "
            log_entry += f"val_loss: {logs.get('val_loss', 'N/A'):.4f}, "
            log_entry += f"acc: {logs.get('categorical_accuracy', 'N/A'):.4f}\n"

            self.output_text.insert(tk.END, log_entry)
            self.output_text.see(tk.END)

        # 更新窗口
        self.progress_window.update()

    def _training_completed(self, train_loss, train_acc, test_loss, test_acc, model_name):
        """训练完成"""
        if hasattr(self, 'progress_window') and self.progress_window.winfo_exists():
            self.progress_window.destroy()

        messagebox.showinfo(
            "训练完成",
            f"✅ 模型训练完成！\n\n"
            f"训练损失: {train_loss:.4f}\n"
            f"训练准确率: {train_acc:.2%}\n"
            f"测试损失: {test_loss:.4f}\n"
            f"测试准确率: {test_acc:.2%}\n\n"
            f"模型已保存至: {model_name}.h5"
        )
        self._restore_ui_state()

    def _training_failed(self, error_msg):
        """训练失败"""
        if hasattr(self, 'progress_window') and self.progress_window.winfo_exists():
            self.progress_window.destroy()

        messagebox.showerror("训练失败", f"模型训练失败:\n{error_msg}")
        self._restore_ui_state()

    def _cancel_training(self):
        """取消训练"""
        self.training_cancelled = True
        if hasattr(self, 'progress_window') and self.progress_window.winfo_exists():
            self.progress_window.destroy()
        messagebox.showinfo("取消", "训练已取消")
        self._restore_ui_state()

    def train_show_input(self):
        """显示训练模型输入对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - dialog.winfo_reqwidth()) // 2-100
        y = (dialog.winfo_screenheight() - dialog.winfo_reqheight()) // 2-150
        dialog.geometry(f"+{x}+{y}")
        dialog.title("模型训练设置")
        dialog.geometry("400x400")
        dialog.resizable(False, False)
        dialog.transient(self.root)  # 设置为主窗口的子窗口
        dialog.grab_set()  # 模态对话框

        # 创建主框架
        main_frame = tk.Frame(dialog, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 结果变量
        result = [None, None, None, None]

        def on_ok():
            # 验证并获取epoch
            try:
                epoch_value = int(epoch_entry.get())
                if epoch_value <= 0:
                    messagebox.showerror("错误", "训练轮数必须是正整数！", parent=dialog)
                    return
            except ValueError:
                messagebox.showerror("错误", "请输入有效的训练轮数！", parent=dialog)
                return

            # 验证并获取batch_size
            try:
                batch_size_value = int(batch_size_entry.get())
                if batch_size_value <= 0:
                    messagebox.showerror("错误", "批大小必须是正整数！", parent=dialog)
                    return
            except ValueError:
                messagebox.showerror("错误", "请输入有效的批大小！", parent=dialog)
                return

            # 验证并获取学习率
            try:
                lr_value = float(lr_entry.get())
                if lr_value <= 0:
                    messagebox.showerror("错误", "学习率必须是正数！", parent=dialog)
                    return
            except ValueError:
                messagebox.showerror("错误", "请输入有效的学习率！", parent=dialog)
                return

            # 验证并获取模型名称
            model_name_value = model_name_entry.get().strip()
            if not model_name_value:
                messagebox.showerror("错误", "请输入模型名称！", parent=dialog)
                return

            result[0] = epoch_value
            result[1] = batch_size_value
            result[2] = lr_value
            result[3] = model_name_value
            dialog.destroy()

        def on_cancel():
            result[0] = None
            result[1] = None
            result[2] = None
            result[3] = None
            dialog.destroy()

        # 创建输入区域
        input_frame = tk.Frame(main_frame)
        input_frame.pack(fill=tk.X, expand=True)

        row = 0

        # 训练轮数 (epoch)
        tk.Label(input_frame, text="训练轮数 (epoch):", anchor='w').grid(row=row, column=0, sticky='w', pady=(0, 5))
        epoch_entry = tk.Entry(input_frame, width=20)
        epoch_entry.grid(row=row, column=1, sticky='w', pady=(0, 5))
        epoch_entry.insert(0, "100")  # 默认值
        row += 1

        # 批大小 (batch_size)
        tk.Label(input_frame, text="批大小 (batch_size):", anchor='w').grid(row=row, column=0, sticky='w', pady=(0, 5))
        batch_size_entry = tk.Entry(input_frame, width=20)
        batch_size_entry.grid(row=row, column=1, sticky='w', pady=(0, 5))
        batch_size_entry.insert(0, "32")  # 默认值
        row += 1

        # 学习率 (learning_rate)
        tk.Label(input_frame, text="学习率 (learning_rate):", anchor='w').grid(row=row, column=0, sticky='w',
                                                                               pady=(0, 5))
        lr_entry = tk.Entry(input_frame, width=20)
        lr_entry.grid(row=row, column=1, sticky='w', pady=(0, 5))
        lr_entry.insert(0, "0.001")  # 默认值
        row += 1

        # 模型名称 (model_name)
        tk.Label(input_frame, text="模型名称 (model_name):", anchor='w').grid(row=row, column=0, sticky='w',
                                                                              pady=(0, 5))
        model_name_entry = tk.Entry(input_frame, width=20)
        model_name_entry.grid(row=row, column=1, sticky='w', pady=(0, 5))
        model_name_entry.insert(0, "gesture_model")  # 默认值
        row += 1

        # 说明文本
        tk.Label(main_frame,
                 text="\n参数说明:\n"
                      "• epoch: 训练轮数，通常30-200\n"
                      "• batch_size: 每批数据大小，通常16/32/64\n"
                      "• learning_rate: 学习率，通常0.001-0.0001\n"
                      "• model_name: 保存的模型文件名",
                 justify=tk.LEFT, fg="gray").pack(pady=(20, 10))

        # 按钮框架
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)

        tk.Button(button_frame, text="开始训练", command=on_ok, width=15, bg="#4CAF50", fg="white").pack(side=tk.LEFT,
                                                                                                         padx=10)
        tk.Button(button_frame, text="取消", command=on_cancel, width=15, bg="#f44336", fg="white").pack(side=tk.LEFT,
                                                                                                         padx=10)

        # 设置网格权重
        input_frame.columnconfigure(0, weight=1)
        input_frame.columnconfigure(1, weight=0)

        # 等待对话框关闭
        self.root.wait_window(dialog)

        return result[0], result[1], result[2], result[3]

    def run_model_testing(self):
        """运行模型测试"""
        self.update_status("正在启动模型测试...", True)
        self.test_btn.config(state='disabled')
        model_name= self.test_show_input()
        if model_name:
            try:
                messagebox.showinfo("提示", "模型测试时，输入q退出测试")
                result = test_model(model_name)
                if result == 0:
                    messagebox.showerror("错误", "模型测试失败")
                messagebox.showinfo("提示", "测试结束！")


            except Exception as e:
                messagebox.showerror("错误", f"启动模型测试失败:\n{str(e)}")
            finally:
                self.root.after(0, self._restore_ui_state)
        else:
            messagebox.showerror("错误", "模型不存在")
            self.root.after(0, self._restore_ui_state)

    def test_show_input(self):
        """显示测试模型选择对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - dialog.winfo_reqwidth()) // 2-150
        y = (dialog.winfo_screenheight() - dialog.winfo_reqheight()) // 2-200
        dialog.geometry(f"+{x}+{y}")
        dialog.title("选择测试模型")
        dialog.geometry("500x500")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()



        # 创建主框架
        main_frame = tk.Frame(dialog, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 结果变量
        selected_model = [None]

        def load_model_list():
            """加载模型目录下的所有模型文件"""
            model_dir = "models"
            model_files = []

            # 检查模型目录是否存在
            if not os.path.exists(model_dir):
                os.makedirs(model_dir, exist_ok=True)
                return model_files

            # 获取所有.h5和.hdf5文件
            for file in os.listdir(model_dir):
                if file.endswith(('.h5', '.hdf5')):
                    model_files.append(file)

            # 按文件名排序
            model_files.sort()
            return model_files

        def refresh_model_list():
            """刷新模型列表"""
            model_listbox.delete(0, tk.END)
            models = load_model_list()

            if not models:
                model_listbox.insert(tk.END, "未找到模型文件")
                select_button.config(state='disabled')
            else:
                for model_file in models:
                    model_listbox.insert(tk.END, model_file)
                select_button.config(state='normal')

            # 更新状态标签
            status_label.config(text=f"找到 {len(models)} 个模型文件")

        def on_model_select(event):
            """当选择模型时更新信息"""
            selection = model_listbox.curselection()
            if selection:
                selected_file = model_listbox.get(selection[0])
                if selected_file != "未找到模型文件":
                    # 显示模型信息
                    model_path = os.path.join("models", selected_file)
                    file_size = os.path.getsize(model_path) / (1024 * 1024)  # MB
                    model_info_label.config(
                        text=f"选中模型: {selected_file}\n文件大小: {file_size:.2f} MB"
                    )

        def on_ok():
            """确认选择"""
            selection = model_listbox.curselection()
            if not selection:
                messagebox.showwarning("警告", "请选择一个模型文件！", parent=dialog)
                return

            selected_file = model_listbox.get(selection[0])
            if selected_file == "未找到模型文件":
                messagebox.showwarning("警告", "没有可用的模型文件！", parent=dialog)
                return

            selected_model[0] = selected_file
            dialog.destroy()

        def on_cancel():
            """取消选择"""
            selected_model[0] = None
            dialog.destroy()

        def on_refresh():
            """刷新模型列表"""
            refresh_model_list()

        # 标题
        title_label = tk.Label(main_frame, text="选择要测试的模型",
                               font=('微软雅黑', 14, 'bold'))
        title_label.pack(pady=(0, 10))

        # 刷新按钮框架
        refresh_frame = tk.Frame(main_frame)
        refresh_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Button(refresh_frame, text="🔄 刷新列表", command=on_refresh,
                  bg="#3498db", fg="white").pack(side=tk.RIGHT)

        # 状态标签
        status_label = tk.Label(main_frame, text="正在加载模型列表...",
                                fg="gray", font=('微软雅黑', 9))
        status_label.pack(anchor='w', pady=(0, 5))

        # 模型列表框架
        list_frame = tk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 列表标签
        list_label_frame = tk.Frame(list_frame)
        list_label_frame.pack(fill=tk.X)

        tk.Label(list_label_frame, text="可用的模型文件:",
                 font=('微软雅黑', 10, 'bold')).pack(anchor='w')

        # 列表框和滚动条
        listbox_frame = tk.Frame(list_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        model_listbox = tk.Listbox(
            listbox_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            font=('微软雅黑', 10),
            height=4
        )
        model_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        model_listbox.bind('<<ListboxSelect>>', on_model_select)

        scrollbar.config(command=model_listbox.yview)

        # 模型信息标签
        model_info_label = tk.Label(
            main_frame,
            text="请从列表中选择一个模型文件",
            justify=tk.LEFT,
            font=('微软雅黑', 9),
            bg="#f8f9fa",
            relief=tk.SUNKEN,
            padx=10,
            pady=8
        )
        model_info_label.pack(fill=tk.X, pady=(0, 10))

        # 说明文本
        info_text = tk.Label(
            main_frame,
            text="💡 提示:\n"
                 "• 模型文件应该保存在 '模型' 目录下\n"
                 "• 支持 .h5 和 .hdf5 格式的文件\n"
                 "• 点击刷新按钮更新文件列表",
            justify=tk.LEFT,
            font=('微软雅黑', 8),
            fg="gray",
            bg="#f0f0f0",
            relief=tk.RIDGE,
            padx=10,
            pady=8
        )
        info_text.pack(fill=tk.X, pady=(0, 10))

        # 按钮框架
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)

        select_button = tk.Button(
            button_frame,
            text="开始测试",
            command=on_ok,
            width=15,
            bg="#27ae60",
            fg="white",
            font=('微软雅黑', 10, 'bold')
        )
        select_button.pack(side=tk.LEFT, padx=10)

        tk.Button(
            button_frame,
            text="取消",
            command=on_cancel,
            width=15,
            bg="#e74c3c",
            fg="white",
            font=('微软雅黑', 10)
        ).pack(side=tk.LEFT, padx=10)

        # 初始化加载模型列表
        refresh_model_list()

        # 等待对话框关闭
        self.root.wait_window(dialog)

        return selected_model[0]

    def on_closing(self):
        """关闭窗口时的处理"""
        if messagebox.askokcancel("退出", "确定要退出手语识别系统吗？"):
            self.root.quit()
            self.root.destroy()


def main():
    root = tk.Tk()
    app = SignLanguageApp(root)

    # 绑定关闭事件
    root.protocol("WM_DELETE_WINDOW", app.on_closing)

    # 居中显示
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)-100
    root.geometry(f'{width}x{height}+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()