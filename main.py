import tkinter as tk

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
    
points = get_points(Vscreen)
pointA, pointB, pointC = points[0], points[1], points[2]

print_Vscreen(Vscreen, mode=1)

draw_line(pointA, pointB)
draw_line(pointB, pointC)
draw_line(pointC, pointA)
print_Vscreen(Vscreen, mode=1)

fill_triangle(Vscreen)
print_Vscreen(Vscreen, mode=1)
