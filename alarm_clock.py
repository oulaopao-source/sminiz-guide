import tkinter as tk
from tkinter import ttk, messagebox
import itertools
import time
import threading
import datetime
import winsound

class AlarmClock:
    def __init__(self, root):
        self.root = root
        self.root.title("桌面闹钟")
        self.root.geometry("420x480")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.alarm_time = None
        self.alarm_active = False
        self.alarm_triggered = False
        self.beep_running = False
        self._flash_after_id = None

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TButton", font=("Microsoft YaHei", 11, "bold"), padding=8)

        self.build_ui()
        self.update_clock()

    def build_ui(self):
        title = tk.Label(
            self.root, text="⏰ 桌面闹钟",
            font=("Microsoft YaHei", 20, "bold"),
            bg="#1e1e2e", fg="#cdd6f4"
        )
        title.pack(pady=(25, 10))

        clock_frame = tk.Frame(self.root, bg="#313244", bd=0, highlightthickness=0)
        clock_frame.pack(pady=10, padx=40, fill="x")

        self.clock_label = tk.Label(
            clock_frame,
            text="00:00:00",
            font=("Consolas", 48, "bold"),
            bg="#313244", fg="#89b4fa"
        )
        self.clock_label.pack(pady=15, padx=20)

        self.date_label = tk.Label(
            clock_frame,
            text="",
            font=("Microsoft YaHei", 13),
            bg="#313244", fg="#a6adc8"
        )
        self.date_label.pack(pady=(0, 12))

        sep = tk.Frame(self.root, bg="#45475a", height=1)
        sep.pack(fill="x", padx=60, pady=8)

        alarm_frame = tk.Frame(self.root, bg="#1e1e2e")
        alarm_frame.pack(pady=10)

        tk.Label(
            alarm_frame, text="闹钟时间",
            font=("Microsoft YaHei", 14, "bold"),
            bg="#1e1e2e", fg="#cdd6f4"
        ).grid(row=0, column=0, columnspan=4, pady=(0, 10))

        tk.Label(alarm_frame, text="时", font=("Microsoft YaHei", 12),
                 bg="#1e1e2e", fg="#a6adc8").grid(row=1, column=0, padx=(0, 3))
        self.hour_var = tk.StringVar(value="07")
        self.hour_spin = ttk.Spinbox(
            alarm_frame, from_=0, to=23, textvariable=self.hour_var,
            width=4, font=("Consolas", 16), justify="center"
        )
        self.hour_spin.grid(row=1, column=1, padx=3)

        tk.Label(alarm_frame, text="分", font=("Microsoft YaHei", 12),
                 bg="#1e1e2e", fg="#a6adc8").grid(row=1, column=2, padx=3)
        self.min_var = tk.StringVar(value="00")
        self.min_spin = ttk.Spinbox(
            alarm_frame, from_=0, to=59, textvariable=self.min_var,
            width=4, font=("Consolas", 16), justify="center"
        )
        self.min_spin.grid(row=1, column=3, padx=3)

        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=15)

        self.start_btn = tk.Button(
            btn_frame, text="🔔 设置闹钟", font=("Microsoft YaHei", 12, "bold"),
            bg="#a6e3a1", fg="#1e1e2e", activebackground="#94e2d5",
            relief="flat", padx=20, pady=8, cursor="hand2",
            command=self.set_alarm,
            borderwidth=0
        )
        self.start_btn.pack(side="left", padx=8)

        self.stop_btn = tk.Button(
            btn_frame, text="🔕 关闭闹钟", font=("Microsoft YaHei", 12, "bold"),
            bg="#f38ba8", fg="#1e1e2e", activebackground="#eba0ac",
            relief="flat", padx=20, pady=8, cursor="hand2",
            command=self.stop_alarm,
            borderwidth=0, state="disabled"
        )
        self.stop_btn.pack(side="left", padx=8)

        self.status_label = tk.Label(
            self.root, text="",
            font=("Microsoft YaHei", 11),
            bg="#1e1e2e", fg="#a6adc8"
        )
        self.status_label.pack(pady=12)

        self.countdown_label = tk.Label(
            self.root, text="",
            font=("Microsoft YaHei", 10),
            bg="#1e1e2e", fg="#6c7086"
        )
        self.countdown_label.pack()

    def update_clock(self):
        now = datetime.datetime.now()
        self.clock_label.config(text=now.strftime("%H:%M:%S"))
        weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        weekday_str = weekdays[now.weekday()]
        self.date_label.config(text=f"{now.year}年{now.month}月{now.day}日 {weekday_str}")

        if self.alarm_active and not self.alarm_triggered:
            remaining = self.seconds_until_alarm()
            if remaining > 0:
                h, remainder = divmod(remaining, 3600)
                m, s = divmod(remainder, 60)
                self.countdown_label.config(
                    text=f"距离闹钟响铃: {h}时{m}分{s}秒"
                )
            else:
                self.trigger_alarm()

        self.root.after(1000, self.update_clock)

    def seconds_until_alarm(self):
        if not self.alarm_time:
            return -1
        now = datetime.datetime.now()
        alarm_dt = now.replace(hour=self.alarm_time[0], minute=self.alarm_time[1], second=0, microsecond=0)
        if alarm_dt <= now:
            alarm_dt += datetime.timedelta(days=1)
        return int((alarm_dt - now).total_seconds())

    def set_alarm(self):
        try:
            h = int(self.hour_var.get())
            m = int(self.min_var.get())
            if not (0 <= h <= 23 and 0 <= m <= 59):
                raise ValueError
        except ValueError:
            messagebox.showerror("输入错误", "请输入有效的时间（时: 0-23, 分: 0-59）")
            return

        self.alarm_time = (h, m)
        self.alarm_active = True
        self.alarm_triggered = False

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.hour_spin.config(state="disabled")
        self.min_spin.config(state="disabled")

        self.status_label.config(
            text=f"✅ 闹钟已设置: {h:02d}:{m:02d}",
            fg="#a6e3a1"
        )

    def trigger_alarm(self):
        self.alarm_triggered = True
        self.beep_running = True

        self.status_label.config(text="⏰ 闹钟响了！", fg="#fab387")
        self.countdown_label.config(text="")

        def beep_loop():
            for freq in itertools.cycle([1200, 1000]):
                if not self.beep_running:
                    break
                winsound.Beep(freq, 400)
                time.sleep(0.3)

        threading.Thread(target=beep_loop, daemon=True).start()

        def flash_alarm():
            if not self.beep_running:
                return
            bg = self.status_label.cget("fg")
            self.status_label.config(fg="#f38ba8" if bg == "#fab387" else "#fab387")
            self._flash_after_id = self.root.after(500, flash_alarm)

        flash_alarm()

    def stop_alarm(self):
        self.alarm_active = False
        self.alarm_triggered = False
        self.beep_running = False
        self.alarm_time = None

        if self._flash_after_id is not None:
            self.root.after_cancel(self._flash_after_id)
            self._flash_after_id = None

        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.hour_spin.config(state="normal")
        self.min_spin.config(state="normal")

        self.status_label.config(text="", fg="#a6adc8")
        self.countdown_label.config(text="")


if __name__ == "__main__":
    root = tk.Tk()
    app = AlarmClock(root)
    root.mainloop()
