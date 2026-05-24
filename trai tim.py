import turtle as t  
import math

t.bgcolor('black')
t.color('red')
t.speed(0)

for i in range(5, 35, 5):
    t.penup()
    t.goto(0, -i * 2)
    t.pendown()
    for a in range(360):
        r = math.radians(a)
        x = 16 * (math.sin(r)**3) * i
        y = (13 * math.cos(r) - 5 * math.cos(2*r) 
             - 2 * math.cos(3*r) - math.cos(4*r)) * i
        t.goto(x, y)

t.hideturtle()
t.done()
