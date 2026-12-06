import random
from theme.colors import NAVY, DEEP_BLUE

def draw_space_background(canvas):
    """Draw a simple starry-night background and soft cloud-like bands."""
    def redraw(event=None):
        canvas.delete("all")
        w = max(canvas.winfo_width(), 2)
        h = max(canvas.winfo_height(), 2)
        canvas.create_rectangle(0, 0, w, h, fill=NAVY, outline=NAVY)
        rng = random.Random(9)
        for _ in range(150):
            x, y = rng.randrange(w), rng.randrange(max(1, int(h * .72)))
            radius = rng.choice([1, 1, 2])
            canvas.create_oval(x, y, x+radius, y+radius, fill="#BFCBFF", outline="")
        # Layered cloud bands near the bottom
        for i, color in enumerate(["#273B7B", "#5266A0", "#9AA6CC", "#D8D9E8"]):
            y = int(h * (.72 + i * .055))
            canvas.create_oval(-w*.1, y, w*1.1, h*1.18,
                               fill=color, outline=color)
    canvas.bind("<Configure>", redraw)
