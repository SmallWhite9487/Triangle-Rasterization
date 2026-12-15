import math
import tkinter as tk
from tkinter import messagebox

Vscreen = [[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
           [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]]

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

def draw_line(PA, PB):
    T_point = PA.copy()
    operation = []

    dx = PB[0] - PA[0]
    dy = PB[1] - PA[1]

    Vscreen[T_point[1]][T_point[0]] = 1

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
        Vscreen[T_point[1]][T_point[0]] = 1

    print("operation:", operation)

def fill_triangle(Vscreen):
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
            Vscreen[y][x] = 1
    
def init_ui():
    global UI
    UI = tk.Tk()
    UI.title("Triangle Rasterization") 
    UI.geometry(f'{1024}x{720}+{0}+{0}')
    UI.resizable(True, True)
    UI.configure()
    tk.Label(UI, text="Triangle Rasterization",anchor="n",font=("Arial", 16)).pack(pady=10)

def grid():
    width = tk.StringVar(value="18")
    height = tk.StringVar(value="18")
    aspect = tk.StringVar(value="自动")
    refresh_time = tk.StringVar(value="40")
    status = tk.StringVar()
    selected = set()
    buttons = []
    completed = False
    building = False
    pending_job = None
    aspect_ratio = None

    controls = tk.Frame(UI)
    controls.pack(pady=5)
    tk.Label(controls, text="長度（1–640）").pack(side="left")
    tk.Entry(controls, textvariable=width, width=5).pack(side="left", padx=4)
    tk.Label(controls, text="高度（1–480）").pack(side="left")
    tk.Entry(controls, textvariable=height, width=5).pack(side="left", padx=4)
    tk.Label(controls, text="長高比").pack(side="left")
    tk.Entry(controls, textvariable=aspect, width=7).pack(side="left", padx=4)
    tk.Label(controls, text="每行刷新延遲(ms)").pack(side="left")
    tk.Entry(controls, textvariable=refresh_time, width=6).pack(side="left", padx=4)
    tk.Label(UI, textvariable=status).pack(pady=5)
    display = tk.Frame(UI)
    display.pack(fill="both", expand=True, padx=10, pady=5)

    def cancel_pending():
        nonlocal pending_job
        if pending_job is not None:
            UI.after_cancel(pending_job)
            pending_job = None

    def cell_geometry(column, row):
        columns = len(Vscreen[0])
        rows = len(Vscreen)
        ratio = aspect_ratio if aspect_ratio is not None else columns / rows
        available_width = display.winfo_width()
        available_height = display.winfo_height()
        if available_width / available_height >= ratio:
            grid_height = available_height
            grid_width = grid_height * ratio
        else:
            grid_width = available_width
            grid_height = grid_width / ratio
        left = (available_width - grid_width) / 2
        top = (available_height - grid_height) / 2
        x1 = round(left + column * grid_width / columns)
        y1 = round(top + row * grid_height / rows)
        x2 = round(left + (column + 1) * grid_width / columns)
        y2 = round(top + (row + 1) * grid_height / rows)
        return x1, y1, max(1, x2 - x1), max(1, y2 - y1)

    def position_button(button, column, row):
        x, y, cell_width, cell_height = cell_geometry(column, row)
        button.config(borderwidth=1 if min(cell_width, cell_height) >= 5 else 0)
        button.place(x=x, y=y, width=cell_width, height=cell_height)

    def resize_grid(event):
        columns = len(Vscreen[0])
        for index, button in enumerate(buttons):
            position_button(button, index % columns, index // columns)

    display.bind("<Configure>", resize_grid)

    def select_point(column, row):
        if completed or building:
            return
        point = (column, row)
        if point in selected:
            selected.remove(point)
        elif len(selected) < 3:
            selected.add(point)
        else:
            status.set("最多選擇 3 個點；再次點擊已經選中的點可以取消")
            return
        buttons[row * len(Vscreen[0]) + column].config(
            bg="lightblue" if point in selected else "white"
        )
        status.set(f"已選擇 {len(selected)}/3 個點")
        confirm.config(state="normal" if len(selected) == 3 and not building else "disabled")

    def reset_grid():
        nonlocal completed, building, pending_job, aspect_ratio
        try:
            columns = int(width.get())
            rows = int(height.get())
        except ValueError:
            messagebox.showerror("網格尺寸錯誤", "請輸入整數長度和高度。", parent=UI)
            return
        if not (1 <= columns <= 640 and 1 <= rows <= 480 and columns * rows >= 3):
            messagebox.showerror(
                "網格尺寸錯誤",
                "長度須為 1–640，高度須為 1–480，且至少有 3 個格子。",
                parent=UI,
            )
            return

        ratio_text = aspect.get().strip()
        new_ratio = None
        if ratio_text != "自动":
            try:
                ratio_width, ratio_height = map(float, ratio_text.split(":"))
                if not (math.isfinite(ratio_width) and math.isfinite(ratio_height)
                        and ratio_width > 0 and ratio_height > 0):
                    raise ValueError
                new_ratio = ratio_width / ratio_height
                if not math.isfinite(new_ratio) or new_ratio <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "長高比錯誤", "請輸入“自動”或正數比例，例如 16:9。", parent=UI
                )
                return

        cancel_pending()
        for button in buttons:
            button.destroy()
        buttons.clear()
        Vscreen[:] = [[0] * columns for _ in range(rows)]
        aspect_ratio = new_ratio
        completed = False
        building = True
        selected.clear()
        confirm.config(state="disabled")

        def build_buttons():
            nonlocal building, pending_job
            pending_job = None
            try:
                for index in range(len(buttons), min(len(buttons) + 200, columns * rows)):
                    column = index % columns
                    row = index // columns
                    button = tk.Button(
                        display, bg="white", activebackground="lightblue",
                        relief="solid", highlightthickness=0,
                        command=lambda x=column, y=row: select_point(x, y),
                    )
                    buttons.append(button)
                    position_button(button, column, row)
            except tk.TclError as error:
                status.set("格子創建失敗，請降低分辨率並重置")
                messagebox.showerror("格子創建失敗", str(error), parent=UI)
                return
            if len(buttons) < columns * rows:
                status.set(f"正在创建格子：{len(buttons)}/{columns * rows}")
                pending_job = UI.after(1, build_buttons)
            else:
                building = False
                status.set(f"已選擇 {len(selected)}/3 個點")
                confirm.config(state="normal" if len(selected) == 3 else "disabled")

        build_buttons()

    def show_result():
        nonlocal completed, pending_job
        try:
            delay = int(refresh_time.get())
        except ValueError:
            messagebox.showerror("刷新时间错误", "请输入整数毫秒数。", parent=UI)
            return
        if not 1 <= delay <= 60000:
            messagebox.showerror("刷新時間錯誤", "刷新時間須為 1–60000 毫秒。", parent=UI)
            return

        points = [list(point) for point in sorted(selected, key=lambda point: (point[1], point[0]))]
        for index in range(3):
            draw_line(points[index], points[(index + 1) % 3])
        fill_triangle(Vscreen)
        completed = True
        confirm.config(state="disabled")
        for button in buttons:
            button.config(bg="white", state="disabled")

        def refresh_row(row):
            nonlocal pending_job
            pending_job = None
            columns = len(Vscreen[0])
            for column, pixel in enumerate(Vscreen[row]):
                buttons[row * columns + column].config(bg="black" if pixel else "white")
            if row + 1 < len(Vscreen):
                status.set(f"正在刷新：{row + 1}/{len(Vscreen)} 行")
                pending_job = UI.after(delay, lambda: refresh_row(row + 1))
            else:
                status.set("繪製完成；點擊“應用 / 重置”重新選擇頂點")

        refresh_row(0)

    tk.Button(controls, text="應用 / 重置", command=reset_grid).pack(side="left", padx=8)
    confirm = tk.Button(controls, text="確認", command=show_result, state="disabled")
    confirm.pack(side="left")
    reset_grid()

if __name__ == "__main__":
    init_ui()
    grid()
    UI.mainloop()
