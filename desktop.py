exec("\n".join(("    " * (len(line) - len(line.lstrip("."))) + line.lstrip(".")) for line in r"""
import ctypes, os, subprocess, time, tkinter as tk, winreg
from ctypes import wintypes
from tkinter import filedialog, messagebox
REG_PATH = r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders'
GUID_KEY = '{754AC886-DF64-4CBA-86B5-F7FBF4FBCEF5}'
VK_ESCAPE = 0x1B
user32 = ctypes.windll.user32
try:
.ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
.user32.SetProcessDPIAware()
user32.GetAsyncKeyState.argtypes = list((ctypes.c_int,))
user32.GetAsyncKeyState.restype = wintypes.SHORT
def is_esc_pressed():
.return (user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000) != 0
def read_reg_backup():
.backup = dict()
.with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ) as k:
..for name in ('Desktop', GUID_KEY):
...try:
....val, rtype = winreg.QueryValueEx(k, name)
....backup.update({name: (val, rtype)})
...except FileNotFoundError:
....pass
.return backup
def write_desktop_reg(target_path):
.with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
..winreg.SetValueEx(k, 'Desktop', 0, winreg.REG_EXPAND_SZ, target_path)
..winreg.SetValueEx(k, GUID_KEY, 0, winreg.REG_EXPAND_SZ, target_path)
def restore_desktop_reg(backup):
.with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
..if 'Desktop' in backup:
...val, rtype = backup.get('Desktop')
...winreg.SetValueEx(k, 'Desktop', 0, rtype, val)
..if GUID_KEY in backup:
...val, rtype = backup.get(GUID_KEY)
...winreg.SetValueEx(k, GUID_KEY, 0, rtype, val)
..else:
...try:
....winreg.DeleteValue(k, GUID_KEY)
...except Exception:
....pass
def restart_explorer():
.subprocess.run(list(('taskkill', '/f', '/im', 'explorer.exe')), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
.time.sleep(0.35)
.subprocess.Popen(list(('explorer.exe',)))
class DesktopSwitcherApp:
.def setup(self, root):
..self.root = root
..self.root.title('Switchable Desktop Folder')
..self.root.geometry('480x270')
..self.root.resizable(False, False)
..self.backup = read_reg_backup()
..self.switched = False
..self.prev_esc = False
..cur_desk_path, _ = self.backup.get('Desktop', (os.path.join(os.path.expanduser('~'), 'Desktop'), 2))
..self.folder_var = tk.StringVar(value=os.path.expandvars(cur_desk_path))
..self.status_var = tk.StringVar(value='Status: Normal Desktop Active')
..tk.Label(root, text='Switchable Desktop Folder', font=('Segoe UI', 14, 'bold')).pack(pady=(12, 2))
..tk.Label(root, text='Swaps your Windows Desktop folder & reloads Explorer.\nPress ESC anytime (even minimized) to restore normal Desktop.', justify='center', fg='#444', font=('Segoe UI', 9)).pack(pady=(0, 8))
..fr = tk.LabelFrame(root, text='Target Desktop Folder', padx=10, pady=8)
..fr.pack(fill='x', padx=16, pady=4)
..row = tk.Frame(fr)
..row.pack(fill='x')
..tk.Entry(row, textvariable=self.folder_var, width=42).pack(side='left', padx=(0, 6))
..tk.Button(row, text='Browse...', command=self.browse).pack(side='left')
..tk.Label(root, textvariable=self.status_var, font=('Segoe UI', 9, 'bold'), fg='#0055aa').pack(pady=(10, 6))
..bf = tk.Frame(root)
..bf.pack(pady=4)
..self.btn_apply = tk.Button(bf, text='Switch to Folder', bg='#2e7d32', fg='white', font=('Segoe UI', 9, 'bold'), width=16, pady=4, command=self.apply_folder)
..self.btn_apply.pack(side='left', padx=8)
..self.btn_restore = tk.Button(bf, text='Restore Normal (ESC)', bg='#c62828', fg='white', font=('Segoe UI', 9, 'bold'), width=18, pady=4, state='disabled', command=self.restore_normal)
..self.btn_restore.pack(side='left', padx=8)
..self.root.protocol('WM_DELETE_WINDOW', self.on_close)
..self.watch_esc()
.def browse(self):
..p = filedialog.askdirectory(initialdir=self.folder_var.get())
..if p:
...self.folder_var.set(p)
.def apply_folder(self):
..target = os.path.normpath(self.folder_var.get().strip())
..if not os.path.isdir(target):
...messagebox.showerror('Folder Not Found', 'Please choose an existing folder.')
...return
..if not self.switched:
...self.backup = read_reg_backup()
..try:
...write_desktop_reg(target)
...restart_explorer()
..except Exception as e:
...messagebox.showerror('Error', str(e))
...return
..self.switched = True
..self.btn_restore.config(state='normal')
..self.status_var.set(f'Switched to: {os.path.basename(target) or target} (Press ESC to revert)')
.def restore_normal(self):
..if not self.switched:
...return
..try:
...restore_desktop_reg(self.backup)
...restart_explorer()
..except Exception as e:
...messagebox.showerror('Restore Error', str(e))
...return
..self.switched = False
..self.btn_restore.config(state='disabled')
..self.status_var.set('Status: Normal Desktop Restored!')
.def watch_esc(self):
..cur_esc = is_esc_pressed()
..if cur_esc and not self.prev_esc and self.switched:
...self.restore_normal()
..self.prev_esc = cur_esc
..self.root.after(30, self.watch_esc)
.def on_close(self):
..if self.switched:
...self.restore_normal()
..self.root.destroy()
root = tk.Tk()
app = DesktopSwitcherApp()
app.setup(root)
root.mainloop()
""".splitlines()))