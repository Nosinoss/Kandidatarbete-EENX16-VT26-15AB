import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from matplotlib.animation import FuncAnimation
import numpy as np

# Animation state
running = False
x = np.linspace(0, 2*np.pi, 200)
phase = 0

# Create figure
fig = plt.figure(figsize=(4, 3))
ax = fig.add_axes([0.1, 0.3, 0.8, 0.6])
line, = ax.plot(x, np.sin(x))
ax.set_ylim(-1.2, 1.2)

# Button callback
def toggle(event):
    global running
    running = not running
    if running:
        button.label.set_text("Stop")
    else:
        button.label.set_text("Start")

# Add button
button_ax = fig.add_axes([0.35, 0.05, 0.3, 0.15])
button = Button(button_ax, "Start")
button.on_clicked(toggle)

# Animation function
def update(frame):
    global phase
    if running:
        phase += 0.1
        line.set_ydata(np.sin(x + phase))
    return line,



# Create animation
ani = FuncAnimation(fig, update, interval=50)

plt.show()