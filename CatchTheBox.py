import tkinter as tk
from tkinter import messagebox
import random
import os

HIGHSCORE_FILE = "highscore.txt"

class CatchTheBoxGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Catch the Box - Pro Edition")
        self.root.geometry("540x560")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        # Game State Variables
        self.score = 0
        self.time_left = 30
        self.is_playing = False
        self.is_paused = False
        self.difficulty = "Medium"
        self.box_size = 45
        self.auto_move_delay = None
        self.timer_id = None
        self.move_id = None
        self.high_score = self.load_high_score()

        # Main Container Frames
        self.menu_frame = tk.Frame(root, bg="#1e1e2e")
        self.game_frame = tk.Frame(root, bg="#1e1e2e")

        self.setup_menu()
        self.setup_game_ui()
        self.show_menu()

    # ================= HIGH SCORE HANDLING =================
    def load_high_score(self):
        if os.path.exists(HIGHSCORE_FILE):
            try:
                with open(HIGHSCORE_FILE, "r") as file:
                    return int(file.read().strip())
            except ValueError:
                return 0
        return 0

    def save_high_score(self):
        with open(HIGHSCORE_FILE, "w") as file:
            file.write(str(self.high_score))

    # ================= MAIN MENU SCREEN =================
    def setup_menu(self):
        title = tk.Label(
            self.menu_frame, text="CATCH THE BOX", font=("Arial", 28, "bold"),
            bg="#1e1e2e", fg="#89b4fa"
        )
        title.pack(pady=(60, 10))

        self.menu_highscore_label = tk.Label(
            self.menu_frame, text=f"High Score: {self.high_score}",
            font=("Arial", 14, "bold"), bg="#1e1e2e", fg="#f9e2af"
        )
        self.menu_highscore_label.pack(pady=(0, 30))

        subtitle = tk.Label(
            self.menu_frame, text="Select Difficulty:", font=("Arial", 13),
            bg="#1e1e2e", fg="#cdd6f4"
        )
        subtitle.pack(pady=10)

        difficulties = [
            ("Easy (Big Box)", "Easy", "#a6e3a1"),
            ("Medium (Normal Box)", "Medium", "#89dceb"),
            ("Hard (Small & Moving Box)", "Hard", "#f38ba8")
        ]

        for text, level, color in difficulties:
            btn = tk.Button(
                self.menu_frame, text=text, font=("Arial", 12, "bold"),
                bg=color, fg="#11111b", width=25, pady=8, bd=0, cursor="hand2",
                command=lambda lvl=level: self.start_game(lvl)
            )
            btn.pack(pady=8)

    def show_menu(self):
        self.stop_loops()
        self.is_playing = False
        self.is_paused = False
        self.game_frame.pack_forget()
        self.menu_highscore_label.config(text=f"High Score: {self.high_score}")
        self.menu_frame.pack(fill="both", expand=True)

    # ================= GAMEPLAY SCREEN =================
    def setup_game_ui(self):
        self.info_label = tk.Label(
            self.game_frame, text="", font=("Arial", 12, "bold"),
            bg="#1e1e2e", fg="#cdd6f4"
        )
        self.info_label.pack(pady=(15, 5))

        self.highscore_label = tk.Label(
            self.game_frame, text="", font=("Arial", 11),
            bg="#1e1e2e", fg="#f9e2af"
        )
        self.highscore_label.pack(pady=(0, 10))

        btn_frame = tk.Frame(self.game_frame, bg="#1e1e2e")
        btn_frame.pack(pady=5)

        self.pause_button = tk.Button(
            btn_frame, text="Pause", font=("Arial", 11, "bold"),
            bg="#f9e2af", fg="#11111b", width=10, pady=4, bd=0, cursor="hand2",
            command=self.toggle_pause
        )
        self.pause_button.pack(side="left", padx=8)

        menu_button = tk.Button(
            btn_frame, text="Main Menu", font=("Arial", 11, "bold"),
            bg="#cba6f7", fg="#11111b", width=10, pady=4, bd=0, cursor="hand2",
            command=self.show_menu
        )
        menu_button.pack(side="left", padx=8)

        self.canvas = tk.Canvas(
            self.game_frame, width=480, height=370, bg="#2b2b3c",
            highlightthickness=2, highlightbackground="#89b4fa"
        )
        self.canvas.pack(pady=15)

        self.target = self.canvas.create_rectangle(0, 0, 50, 50, fill="#f38ba8", outline="")
        self.pause_text = self.canvas.create_text(
            240, 185, text="PAUSED", font=("Arial", 28, "bold"),
            fill="#f9e2af", state="hidden"
        )
        self.canvas.tag_bind(self.target, "<Button-1>", self.hit_target)

    def start_game(self, level):
        self.stop_loops()
        self.difficulty = level
        self.score = 0
        self.time_left = 30
        self.is_playing = True
        self.is_paused = False

        if level == "Easy":
            self.box_size = 65
            self.auto_move_delay = None
        elif level == "Medium":
            self.box_size = 45
            self.auto_move_delay = None
        elif level == "Hard":
            self.box_size = 30
            self.auto_move_delay = 800

        self.menu_frame.pack_forget()
        self.game_frame.pack(fill="both", expand=True)

        self.pause_button.config(text="Pause", bg="#f9e2af")
        self.canvas.itemconfigure(self.pause_text, state="hidden")
        self.canvas.itemconfigure(self.target, state="normal")
        self.canvas.tag_raise(self.target)

        self.update_stats()
        self.move_target()
        self.timer_id = self.root.after(1000, self.countdown)
        if self.auto_move_delay:
            self.move_id = self.root.after(self.auto_move_delay, self.auto_move_loop)

    def toggle_pause(self):
        if not self.is_playing:
            return

        self.is_paused = not self.is_paused

        if self.is_paused:
            self.stop_loops()
            self.pause_button.config(text="Resume", bg="#a6e3a1")
            self.canvas.itemconfigure(self.target, state="hidden")
            self.canvas.itemconfigure(self.pause_text, state="normal")
        else:
            self.pause_button.config(text="Pause", bg="#f9e2af")
            self.canvas.itemconfigure(self.pause_text, state="hidden")
            self.canvas.itemconfigure(self.target, state="normal")
            self.canvas.tag_raise(self.target)
            self.timer_id = self.root.after(1000, self.countdown)
            if self.auto_move_delay:
                self.move_id = self.root.after(self.auto_move_delay, self.auto_move_loop)

    def hit_target(self, event):
        if not self.is_playing or self.is_paused:
            return
        self.score += 1
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
        self.update_stats()
        self.move_target()

    def move_target(self):
        random_x = random.randint(0, 480 - self.box_size)
        random_y = random.randint(0, 370 - self.box_size)
        self.canvas.coords(
            self.target, random_x, random_y,
            random_x + self.box_size, random_y + self.box_size
        )

    def auto_move_loop(self):
        if self.is_playing and not self.is_paused and self.auto_move_delay:
            self.move_target()
            self.move_id = self.root.after(self.auto_move_delay, self.auto_move_loop)

    def update_stats(self):
        self.info_label.config(
            text=f"Mode: {self.difficulty}  |  Score: {self.score}  |  Time: {self.time_left}s"
        )
        self.highscore_label.config(text=f"Best Score: {self.high_score}")

    def countdown(self):
        if self.is_playing and not self.is_paused:
            if self.time_left > 1:
                self.time_left -= 1
                self.update_stats()
                self.timer_id = self.root.after(1000, self.countdown)
            else:
                self.time_left = 0
                self.update_stats()
                self.is_playing = False
                self.stop_loops()
                messagebox.showinfo(
                    "Game Over",
                    f"Time's up!\nFinal Score: {self.score}\nHigh Score: {self.high_score}"
                )
                self.show_menu()

    def stop_loops(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        if self.move_id:
            self.root.after_cancel(self.move_id)
            self.move_id = None

if __name__ == "__main__":
    window = tk.Tk()
    game = CatchTheBoxGame(window)
    window.mainloop()
