import ast
import math
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from PIL import Image, ImageTk

BASE_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
SCRIPT_DIR = BASE_DIR / "scripts"

def print_Vscreen(Vscreen,mode=0):
    if mode == 0:
        for i in range(len(Vscreen)):
            print(Vscreen[i])
    elif mode == 1:
        for row in Vscreen:
            print(" ".join("#" if pixel else "." for pixel in row))
    
def get_points(Vscreen):
    points = []
    for i in range(len(Vscreen)):
        for j in range(len(Vscreen[i])):
            if Vscreen[i][j] == 1:
                points.append([j, i])
    return points

def mark_pixel(screen, x, y, on_pixel=None):
    if not screen[y][x]:
        screen[y][x] = 1
        if on_pixel is not None:
            on_pixel(x, y)

def draw_line(PA, PB, screen, on_pixel=None):
    T_point = PA.copy()
    operation = []

    dx = PB[0] - PA[0]
    dy = PB[1] - PA[1]

    mark_pixel(screen, T_point[0], T_point[1], on_pixel)

    while T_point != PB:
        # try to get the direction to the PB
        T_dir = []
        if T_point[1] < PB[1]:
            T_dir.append(([T_point[0], T_point[1] + 1], "down"))
        elif T_point[1] > PB[1]:
            T_dir.append(([T_point[0], T_point[1] - 1], "up"))

        if T_point[0] < PB[0]:
            T_dir.append(([T_point[0] + 1, T_point[1]], "right"))
        elif T_point[0] > PB[0]:
            T_dir.append(([T_point[0] - 1, T_point[1]], "left"))
        
        # find the best direction keep the point closest to the line
        best_error = None
        for point, direction in T_dir:
            px = point[0] - PA[0]
            py = point[1] - PA[1]
            error = abs(dx * py - dy * px)

            if best_error is None or error < best_error:
                best_error = error
                best_point = point
                best_direction = direction

        # mark it
        T_point = best_point
        operation.append(best_direction)
        mark_pixel(screen, T_point[0], T_point[1], on_pixel)

    print("operation:", operation)

def fill_triangle(Vscreen, on_pixel=None):
    LNF = [] #lines_needs_fill
    for y in range(len(Vscreen)):
        temp = []
        for x in range(len(Vscreen[y])):
            if Vscreen[y][x] == 1:
                if not temp:
                    temp = [y, x, x]
                else:
                    temp[2] = x
        if temp:
            LNF.append(temp)
    print("lines_needs_fill:", LNF)
    
    for line in LNF:
        y, x_start, x_end = line
        for x in range(x_start, x_end + 1):
            mark_pixel(Vscreen, x, y, on_pixel)

def draw_triangle(points, screen, on_pixel=None):
    triangle = [[0] * len(row) for row in screen]
    for x, y in points:
        mark_pixel(triangle, x, y, on_pixel)
    draw_line(points[0], points[1], triangle, on_pixel)
    draw_line(points[1], points[2], triangle, on_pixel)
    draw_line(points[2], points[0], triangle, on_pixel)
    fill_triangle(triangle, on_pixel)

    for y, row in enumerate(triangle):
        for x, pixel in enumerate(row):
            if pixel:
                screen[y][x] = 1

def triangle_pixel_steps(points, screen):
    pixels = []
    temporary_screen = [[0] * len(row) for row in screen]
    draw_triangle(points, temporary_screen, lambda x, y: pixels.append((x, y)))
    return pixels

##################################################################################################################
##################################################################################################################    

class AutoDraw:
    def __init__(self):
        self.frames = []
        self.size = None
        self.source = None

    def get_script(self):
        return sorted((path.name for path in SCRIPT_DIR.iterdir() if path.is_file()), key=str.casefold)

    def load_script(self, script, width, height):
        frames = []
        size = None
        source = None
        with open(script, "r", encoding="utf-8-sig") as f:
            for line_number, line in enumerate(f, 1):
                if not line.strip():
                    continue
                if not frames and size is None and not line.lstrip().startswith("["):
                    parts = line.strip().split(",", 2)
                    if len(parts) != 3:
                        raise ValueError(f"第 {line_number} 行的標頭格式應為 寬, 高, GIF 路徑。")
                    try:
                        width, height = int(parts[0]), int(parts[1])
                    except ValueError as error:
                        raise ValueError(f"第 {line_number} 行的寬和高必須是整數。") from error
                    if not (1 <= width <= 128 and 1 <= height <= 128):
                        raise ValueError(f"第 {line_number} 行的尺寸必須在 1–128 之間。")
                    source_text = parts[2].strip()
                    if not source_text:
                        raise ValueError(f"第 {line_number} 行缺少 GIF 路徑。")
                    size = (width, height)
                    source = (Path(script).resolve().parent / source_text).resolve()
                    continue
                try:
                    frame = ast.literal_eval(line.strip())
                except (ValueError, SyntaxError) as error:
                    raise ValueError(f"第 {line_number} 行格式錯誤。") from error
                if not isinstance(frame, list):
                    raise ValueError(f"第 {line_number} 行必須是三角形列表。")
                for triangle in frame:
                    if not isinstance(triangle, list) or len(triangle) != 3:
                        raise ValueError(f"第 {line_number} 行的三角形必須有三個頂點。")
                    for point in triangle:
                        if (not isinstance(point, list) or len(point) != 2
                                or any(type(value) is not int for value in point)):
                            raise ValueError(f"第 {line_number} 行的頂點必須是 [x, y] 整數座標。")
                        if not (0 <= point[0] < width and 0 <= point[1] < height):
                            raise ValueError(f"第 {line_number} 行的頂點 {point} 超出網格範圍。")
                frames.append(frame)
        if not frames:
            raise ValueError("腳本沒有任何幀。")
        self.frames = frames
        self.size = size
        self.source = source
    
        

##################################################################################################################
##################################################################################################################    

class TriangleRasterizationUI:
    def __init__(self):
        global UI
        global Vscreen
        UI = tk.Tk()
        UI.title("Triangle Rasterization") 
        UI.geometry(f'{1024}x{720}+{0}+{0}')
        UI.resizable(True, True)
        UI.configure()
        tk.Label(UI, text="Triangle Rasterization",anchor="n",font=("Arial", 16)).pack(pady=10)
        Vscreen = [[0]*32 for _ in range(32)]
        self.row_job = None
        self.playback_job = None
        self.playing = False
        self.drawing_job = None
        self.drawing = False
        self.grid_ready_callback = None
        self.preview_gif = None
        self.preview_image = None
        self.operation_counter = []
        self.auto_script = AutoDraw()
        
    def reset_vscreen(self, width, height):
        global Vscreen

        try:
            width = int(width)
            height = int(height)
            delay = int(self.refresh_time.get())
            if not (1 <= width <= 128 and 1 <= height <= 128 and delay >= 0):
                raise ValueError
        except ValueError:
            messagebox.showerror("輸入錯誤", "請輸入有效的尺寸和非負整數延遲。", parent=UI)
            return False

        if self.row_job is not None:
            UI.after_cancel(self.row_job)
            self.row_job = None

        if self.playback_job is not None:
            UI.after_cancel(self.playback_job)
            self.playback_job = None
        self.cancel_drawing()
        self.grid_ready_callback = None
        self.playing = False
        self.operation_counter.clear()
        self.clear_preview()
        PIXEL.destroy()
        Vscreen = [[0] * width for _ in range(height)]
        self.init_pixel()
        return True

    def clear_preview(self):
        if self.preview_gif is not None:
            self.preview_gif.close()
            self.preview_gif = None
        self.preview_image = None
        self.preview_label.configure(image="", text="沒有 GIF 預覽")
        
    def refresh(self):
        for cell in PIXEL.grid_slaves():
            position = cell.grid_info()
            y = int(position["row"])
            x = int(position["column"])
            pixel = cell.winfo_children()[0]
            if Vscreen[y][x]:
                pixel.configure(bg="black")
            else:
                pixel.configure(bg="white")

    def init_controls(self):
        self.width = tk.StringVar(value="32")
        self.height = tk.StringVar(value="32")
        aspect = tk.StringVar(value="自动")
        self.refresh_time = tk.StringVar(value="10")
        self.script_path = tk.StringVar()
        self.frame_duration = tk.StringVar(value="100")
        self.step_delay = tk.StringVar(value="0")

        controls = tk.Frame(UI)
        controls.pack(side='right', pady=10, padx=10)
        tk.Label(controls, text="長度（1–128）").grid(row=0, column=0)
        tk.Entry(controls, textvariable=self.width, width=5).grid(row=1, column=0, padx=4)
        tk.Label(controls, text="高度（1–128）").grid(row=2, column=0)
        tk.Entry(controls, textvariable=self.height, width=5).grid(row=3, column=0, padx=4)
        tk.Label(controls, text="長高比").grid(row=4, column=0)
        tk.Entry(controls, textvariable=aspect, width=7).grid(row=5, column=0, padx=4)
        tk.Label(controls, text="每行刷新延遲(ms)").grid(row=6, column=0)
        tk.Entry(controls, textvariable=self.refresh_time, width=6).grid(row=7, column=0, padx=4)
        tk.Button(controls, text="重置", command=lambda: self.reset_vscreen(self.width.get(), self.height.get())).grid(row=8, column=0, padx=4)
        tk.Label(controls, text="選擇播放腳本").grid(row=9, column=0)
        self.script_menu = tk.OptionMenu(controls, self.script_path, "")
        self.script_menu.grid(row=10, column=0, padx=4)
        tk.Button(controls, text="刷新腳本列表", command=self.update_script_list).grid(row=11, column=0, padx=4)
        tk.Button(controls, text="瀏覽其他腳本", command=self.select_script).grid(row=12, column=0, padx=4)
        tk.Label(controls, text="每幀時長(ms)").grid(row=13, column=0)
        tk.Entry(controls, textvariable=self.frame_duration, width=6).grid(row=14, column=0, padx=4)
        tk.Label(controls, text="繪製步驟延遲(ms)").grid(row=15, column=0)
        tk.Entry(controls, textvariable=self.step_delay, width=6).grid(row=16, column=0, padx=4)
        tk.Button(controls, text="開始播放", command=self.auto_draw).grid(row=17, column=0, padx=4)
        self.preview_label = tk.Label(controls, text="沒有 GIF 預覽")
        self.preview_label.grid(row=18, column=0, padx=4, pady=5)
        self.update_script_list()

    def get_step_delay(self):
        try:
            delay = int(self.step_delay.get())
            if not 0 <= delay <= 2147483647:
                raise ValueError
        except ValueError as error:
            raise ValueError("繪製步驟延遲必須是非負整數毫秒數。") from error
        return delay

    def cancel_drawing(self):
        if self.drawing_job is not None:
            UI.after_cancel(self.drawing_job)
            self.drawing_job = None
        self.drawing = False

    def animate_pixels(self, pixels, delay, on_complete):
        pixels = iter(pixels)
        self.drawing = True

        def draw_next():
            self.drawing_job = None
            try:
                x, y = next(pixels)
            except StopIteration:
                self.drawing = False
                on_complete()
                return
            Vscreen[y][x] = 1
            if self.playing:
                index = f"{y + 1}.{x * 2}"
                PIXEL.configure(state="normal")
                PIXEL.delete(index, f"{index}+2c")
                PIXEL.insert(index, "██")
                PIXEL.configure(state="disabled")
            else:
                cells = PIXEL.grid_slaves(row=y, column=x)
                if cells:
                    cells[0].winfo_children()[0].configure(bg="black")
            self.drawing_job = UI.after(delay, draw_next)

        draw_next()

    def update_script_list(self):
        try:
            SCRIPT_DIR.mkdir(parents=True, exist_ok=True)
            scripts = self.auto_script.get_script()
        except OSError as error:
            messagebox.showerror("腳本目錄錯誤", str(error), parent=UI)
            return
        menu = self.script_menu["menu"]
        menu.delete(0, "end")
        for script in scripts:
            menu.add_command(label=script, command=lambda name=script: self.script_path.set(name))
        if not self.script_path.get() or (
                not Path(self.script_path.get()).is_absolute() and self.script_path.get() not in scripts):
            self.script_path.set(scripts[0] if scripts else "")

    def select_script(self):
        path = filedialog.askopenfilename(
            parent=UI, title="選擇腳本",
            filetypes=[("文字檔案", "*.txt"), ("所有檔案", "*")],
        )
        if path:
            self.script_path.set(path)

    def auto_draw(self):
        preview = None
        try:
            delay = int(self.frame_duration.get())
            if not 0 <= delay <= 2147483647:
                raise ValueError("每幀時長必須是非負整數毫秒數。")
            step_delay = self.get_step_delay()
            path = self.script_path.get().strip()
            if not path:
                raise ValueError("請先選擇腳本。")
            path = Path(path)
            if not path.is_absolute():
                path = SCRIPT_DIR / path
            self.auto_script.load_script(path, len(Vscreen[0]), len(Vscreen))
            frames = self.auto_script.frames
            if self.auto_script.source is not None:
                preview = Image.open(self.auto_script.source)
                if preview.format != "GIF":
                    raise ValueError("腳本指定的來源檔案不是 GIF。")
                if preview.n_frames != len(frames):
                    raise ValueError(
                        f"GIF 有 {preview.n_frames} 幀，但腳本有 {len(frames)} 幀。"
                    )
        except (ValueError, OSError, UnicodeError) as error:
            if preview is not None:
                preview.close()
            messagebox.showerror("自動繪製錯誤", str(error), parent=UI)
            return

        if self.auto_script.size is not None and self.auto_script.size != (len(Vscreen[0]), len(Vscreen)):
            width, height = self.auto_script.size
            if not self.reset_vscreen(width, height):
                if preview is not None:
                    preview.close()
                return
            self.width.set(str(width))
            self.height.set(str(height))
        else:
            self.clear_preview()
        if self.playback_job is not None:
            UI.after_cancel(self.playback_job)
            self.playback_job = None
        self.cancel_drawing()
        self.grid_ready_callback = None
        if self.row_job is not None:
            UI.after_cancel(self.row_job)
            self.row_job = None
        self.operation_counter.clear()
        self.playing = True
        self.preview_gif = preview

        global PIXEL
        PIXEL.destroy()
        PIXEL = tk.Text(
            UI, width=len(Vscreen[0]) * 2, height=len(Vscreen),
            font=("Consolas", 12), background="white", foreground="black",
            wrap="none", borderwidth=0, highlightthickness=0,
            state="disabled", takefocus=False,
        )
        PIXEL.pack(side='left', padx=20, pady=10)

        def finish_playback():
            global PIXEL
            self.playback_job = None
            self.playing = False
            if self.preview_gif is not None:
                self.preview_gif.close()
                self.preview_gif = None
            PIXEL.destroy()
            self.init_pixel()

        def show_frame(index):
            self.playback_job = None
            if self.preview_gif is not None:
                try:
                    self.preview_gif.seek(index)
                    image = self.preview_gif.convert("RGBA")
                    image.thumbnail((200, 150), Image.Resampling.LANCZOS)
                    self.preview_image = ImageTk.PhotoImage(image, master=UI)
                    self.preview_label.configure(image=self.preview_image, text="")
                except (OSError, EOFError) as error:
                    self.clear_preview()
                    finish_playback()
                    messagebox.showerror("GIF 預覽錯誤", str(error), parent=UI)
                    return
            for row in Vscreen:
                row[:] = [0] * len(row)
            def next_frame():
                if index + 1 < len(frames):
                    self.playback_job = UI.after(delay, lambda: show_frame(index + 1))
                else:
                    self.playback_job = UI.after(delay, finish_playback)

            if step_delay:
                PIXEL.configure(state="normal")
                PIXEL.delete("1.0", "end")
                PIXEL.insert("1.0", "\n".join("  " * len(row) for row in Vscreen))
                PIXEL.configure(state="disabled")
                pixels = (
                    pixel for triangle in frames[index]
                    for pixel in triangle_pixel_steps(triangle, Vscreen)
                )
                self.animate_pixels(pixels, step_delay, next_frame)
            else:
                for triangle in frames[index]:
                    draw_triangle(triangle, Vscreen)
                image_text = "\n".join(
                    "".join("██" if pixel else "  " for pixel in row)
                    for row in Vscreen
                )
                PIXEL.configure(state="normal")
                PIXEL.delete("1.0", "end")
                PIXEL.insert("1.0", image_text)
                PIXEL.configure(state="disabled")
                next_frame()

        show_frame(0)

    def init_pixel(self):
        def on_pixel_click(y, x):
            if self.playing or self.drawing:
                return
            if len(self.operation_counter) == 2:
                try:
                    step_delay = self.get_step_delay()
                except ValueError as error:
                    messagebox.showerror("輸入錯誤", str(error), parent=UI)
                    return
            print(f"Pixel clicked at ({y}, {x})")
            Vscreen[y][x] = 1 - Vscreen[y][x]
            cell = PIXEL.grid_slaves(row=y, column=x)[0]
            pixel = cell.winfo_children()[0]
            if Vscreen[y][x] == 0:
                pixel.configure(bg="white")
            else:
                pixel.configure(bg="black")
            #for _ in Vscreen:
            #    print(_)
                
            self.operation_counter.append([x, y])
            print(self.operation_counter)
            if len(self.operation_counter) >= 3:
                points = self.operation_counter.copy()
                self.operation_counter.clear()
                if step_delay:
                    self.animate_pixels(triangle_pixel_steps(points, Vscreen), step_delay, lambda: None)
                else:
                    draw_triangle(points, Vscreen)
                    self.refresh()
                
        def create_row(y):
            self.row_job = None
            for x in range(len(Vscreen[y])):
                if Vscreen[y][x] == 0:
                    bg_color = "white"
                else:
                    bg_color = "black"
                cell = tk.Frame(PIXEL, width=20, height=20)
                cell.grid(row=y, column=x)
                cell.pack_propagate(False)
                pixel = tk.Button(cell, bg=bg_color, borderwidth=1, relief="solid", command=lambda y=y, x=x: on_pixel_click(y, x))
                pixel.pack(fill="both", expand=True)
            if y + 1 < len(Vscreen):
                self.row_job = UI.after(int(self.refresh_time.get()), lambda: create_row(y + 1))
            elif self.grid_ready_callback is not None:
                callback = self.grid_ready_callback
                self.grid_ready_callback = None
                callback()
        global PIXEL
        PIXEL = tk.Frame(UI)
        PIXEL.pack(side='left', padx=20, pady=10)
        create_row(0) 
    
if __name__ == "__main__":
    app = TriangleRasterizationUI()
    app.init_controls()
    app.init_pixel()
    UI.mainloop()
