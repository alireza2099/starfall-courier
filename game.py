"""Starfall Courier: a small arcade game built with Python and Tkinter."""

from dataclasses import dataclass
import random
import time

WIDTH, HEIGHT = 640, 480
PLAYER_Y = 420
PLAYER_HALF_WIDTH = 25
PLAYER_HALF_HEIGHT = 12
PLAYER_SPEED = 340
TARGET_SCORE = 15
STARTING_LIVES = 3


@dataclass
class FallingObject:
    """A collectible star or a dangerous meteor."""

    x: float
    y: float
    radius: float
    speed: float
    kind: str


class Game:
    """Game rules, independent from the graphical interface."""

    def __init__(self, rng=None):
        self.rng = rng if rng is not None else random.Random()
        self.reset()

    def reset(self):
        self.player_x = WIDTH / 2
        self.score = 0
        self.lives = STARTING_LIVES
        self.objects = []
        self.spawn_timer = 0.6
        self.state = "ready"

    def spawn(self):
        kind = "star" if self.rng.random() < 0.7 else "meteor"
        radius = 12 if kind == "star" else 16
        self.objects.append(
            FallingObject(
                self.rng.uniform(radius, WIDTH - radius),
                -radius,
                radius,
                self.rng.uniform(125, 185) + self.score * 5,
                kind,
            )
        )

    def touches_player(self, obj):
        # Circle-to-rectangle collision detection.
        nearest_x = max(self.player_x - PLAYER_HALF_WIDTH,
                        min(obj.x, self.player_x + PLAYER_HALF_WIDTH))
        nearest_y = max(PLAYER_Y - PLAYER_HALF_HEIGHT,
                        min(obj.y, PLAYER_Y + PLAYER_HALF_HEIGHT))
        return (obj.x - nearest_x) ** 2 + (obj.y - nearest_y) ** 2 <= obj.radius ** 2

    def update(self, dt, direction=0):
        if self.state != "playing":
            return
        self.player_x += max(-1, min(1, direction)) * PLAYER_SPEED * dt
        self.player_x = max(PLAYER_HALF_WIDTH, min(WIDTH - PLAYER_HALF_WIDTH, self.player_x))
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn()
            self.spawn_timer += max(0.35, 0.85 - self.score * 0.025)

        remaining = []
        for obj in self.objects:
            obj.y += obj.speed * dt
            if self.touches_player(obj):
                if obj.kind == "star":
                    self.score += 1
                else:
                    self.lives = max(0, self.lives - 1)
            elif obj.y - obj.radius < HEIGHT:
                remaining.append(obj)

        self.objects = remaining
        if self.lives == 0:
            self.state = "lost"
        elif self.score >= TARGET_SCORE:
            self.state = "won"


class ArcadeApp:
    """Tkinter interface, keyboard input, and the animation loop."""

    def __init__(self, root):
        import tkinter as tk

        self.root = root
        root.title("Starfall Courier")
        root.resizable(False, False)
        root.configure(bg="#090e20")
        self.game = Game()
        self.keys = set()
        self.last_time = time.monotonic()
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                bg="#10172c", highlightthickness=0)
        self.canvas.pack()
        self.status = tk.Label(root, text="← → / A D : Move    •    Space : Start / Pause    •    R : Restart",
                               bg="#090e20", fg="#aab9d4", font=("TkDefaultFont", 10),
                               pady=12)
        self.status.pack(fill="x")

        rng = random.Random(7)
        self.background_stars = [
            (rng.randrange(WIDTH), rng.randrange(70, HEIGHT), rng.choice([1, 1, 2]))
            for _ in range(74)
        ]
        root.bind("<KeyPress>", self.on_press)
        root.bind("<KeyRelease>", self.on_release)
        root.bind("<FocusOut>", self.on_blur)
        self.canvas.focus_set()
        self.tick()

    def on_press(self, event):
        key = event.keysym.lower()
        if key in self.keys:
            return
        self.keys.add(key)
        if key == "space":
            if self.game.state in ("ready", "paused"):
                self.game.state = "playing"
            elif self.game.state == "playing":
                self.game.state = "paused"
            else:
                self.game.reset()
                self.game.state = "playing"
        elif key == "r":
            self.game.reset()
            self.game.state = "playing"

    def on_release(self, event):
        self.keys.discard(event.keysym.lower())

    def on_blur(self, _event):
        self.keys.clear()
        if self.game.state == "playing":
            self.game.state = "paused"

    def tick(self):
        now = time.monotonic()
        dt = min(now - self.last_time, 0.05)
        self.last_time = now
        direction = int(bool(self.keys & {"right", "d"})) - int(bool(self.keys & {"left", "a"}))
        self.game.update(dt, direction)
        self.draw()
        self.root.after(16, self.tick)

    def draw(self):
        c = self.canvas
        g = self.game
        c.delete("all")
        for x, y, r in self.background_stars:
            c.create_oval(x-r, y-r, x+r, y+r, fill="#526282", outline="")
        c.create_rectangle(0, 0, WIDTH, 62, fill="#0a1021", outline="")
        c.create_text(24, 19, text="STARFALL COURIER", anchor="w",
                      font=("TkDefaultFont", 13, "bold"), fill="#e5edf9")
        c.create_text(24, 43, text=f"Stars  {g.score:02d} / {TARGET_SCORE}",
                      anchor="w", font=("TkDefaultFont", 11), fill="#ffd36a")
        c.create_text(WIDTH-24, 31, text=f"LIVES  {g.lives}", anchor="e",
                      font=("TkDefaultFont", 12, "bold"), fill="#ff9a98")
        c.create_line(0, 62, WIDTH, 62, fill="#26334e")
        for obj in g.objects:
            x, y, r = obj.x, obj.y, obj.radius
            if obj.kind == "star":
                c.create_polygon(x, y-r, x+r, y, x, y+r, x-r, y,
                                 fill="#ffd36a", outline="#fff0b2", width=2)
                c.create_oval(x-3, y-3, x+3, y+3, fill="#fff6d2", outline="")
            else:
                c.create_oval(x-r, y-r, x+r, y+r, fill="#db655d",
                              outline="#ffad9d", width=2)
                c.create_oval(x-8, y-6, x-1, y+1, fill="#9b414a", outline="")
                c.create_oval(x+3, y+2, x+10, y+8, fill="#9b414a", outline="")

        x, y = g.player_x, PLAYER_Y
        c.create_polygon(x-25, y+10, x-17, y-4, x, y-18, x+17, y-4, x+25, y+10,
                         fill="#73dccc", outline="#bbfff0", width=2)
        c.create_rectangle(x-12, y+10, x+12, y+14, fill="#3f9bba", outline="")
        c.create_oval(x-6, y-8, x+6, y+3, fill="#132842", outline="")
        c.create_line(0, 451, WIDTH, 451, fill="#26334e")

        if g.state != "playing":
            messages = {
                "ready": ("Ready to launch?", "Catch 15 golden stars. Avoid the red meteors.", "Press SPACE to start"),
                "paused": ("Paused", "Take a break. Your progress is safe.", "Press SPACE to resume"),
                "won": ("Mission complete!", f"You collected {g.score} stars!", "Press SPACE or R to play again"),
                "lost": ("Mission failed", f"You collected {g.score} of {TARGET_SCORE} stars.", "Press SPACE or R to try again"),
            }
            title, body, action = messages[g.state]
            c.create_rectangle(65, 145, WIDTH-65, 335, fill="#101b32",
                               outline="#3c5470", width=2)
            c.create_text(WIDTH/2, 191, text=title, fill="#e7f2ff",
                          font=("TkDefaultFont", 23, "bold"))
            c.create_text(WIDTH/2, 240, text=body, fill="#b9c8e1",
                          font=("TkDefaultFont", 12))
            c.create_text(WIDTH/2, 288, text=action, fill="#73dccc",
                          font=("TkDefaultFont", 13, "bold"))


def main():
    import tkinter as tk

    root = tk.Tk()
    ArcadeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
