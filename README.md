# 🐍 Cobrapad

![cobrapad_logo.jpg](https://github.com/user-attachments/assets/d1f0e55c-b7e5-471c-a0b0-bec89466dc4e)



**A tiny, beginner-friendly 2D game library for Python, built on SDL2.**

Draw shapes, show images and text, play sounds, detect collisions and move a camera, all in a few lines of code.

### Open a window
```python
import cobrapad

cobrapad.open_screen(width=800, height=600, title="My Game")
cobrapad.screen.paint("black")

player = cobrapad.draw.Rect(100, 100, 50, 50, "red")

def update():
    if cobrapad.keys.pressed("right"):
        player.x += 5
    if cobrapad.keys.pressed("left"):
        player.x -= 5

cobrapad.run(callback=update)
cobrapad.close()
```

---

## ✨ Features

- 🎨 **Shapes:** rectangles, circles, ovals, lines, polygons
- 🖼️ **Images, backgrounds and frame animations**
- 🔤 **Text and input boxes** (TTF fonts, UTF-8)
- 🔘 **Buttons** with click / hover / leave callbacks
- 🔊 **Sound effects and music**
- 💥 **Collision detection** between rectangles, images, circles, ovals and polygons
- 🎥 **Camera** with follow, smooth move and screen shake
- ⏱️ **Timers** and **built-in movement** (`moves`, `movesBy`)
- 60 FPS loop with delta-time movement

## 📦 Installation

```bash
pip install cobrapad
```

Requires Python 3.9+. SDL2, SDL2_ttf and SDL2_mixer are installed automatically through `pysdl2-dll`.

## 🚀 Quick start

### Draw shapes

```python
import cobrapad as cp

cp.open_screen(width=800, height=600, title="Shapes") 
cp.draw.Rect(50, 50, 100, 60, "orange")
cp.draw.Circle(300, 200, 40, "hot_pink")
cp.draw.Oval(500, 200, 80, 40, "teal")
cp.draw.Line(0, 0, 800, 600, 4, "white")
cp.draw.Polygon(400, 300, [(0, -40), (40, 40), (-40, 40)], "gold")
cp.run()
cp.close()
```



### Collisions

```python
player = cp.draw.Rect(100, 100, 50, 50, "red")
enemy = cp.draw.Rect(120, 110, 50, 50, "blue")

def update():
    if cp.collide(player, enemy):
        print("hit!")

# shrink the hitbox by 15 px on every side (useful for images with transparent edges)
player.hitbox_pay = 15

cp.run(callback=update)
```

### Text

```python
cp.display.text("Score: 0", 20, 20, 24, "white", "fonts/myfont.ttf")
```

## 🎨 Colors

Use any color name from the built-in list, for example `red`, `sky_blue`, `dark_green`, `hot_pink`, `gold`, `midnight_blue`, `forest_green`, `coral`, `mint`, `charcoal`. Spaces and capitals are ignored (`"Sky Blue"` works).



## ⚠️ Notes

- Call `open_screen()` first, and `open_audio()` before loading sounds.
- Fonts are loaded from a `.ttf` file path you provide.
- Cobrapad is in **alpha**: the API may change between versions.
- If you use Cobrapad on Pydroid 3, you must write `import sdl2` at the top of your code.

## 🤝 Contributing

Issues and pull requests are welcome. If you find a bug, please open an issue with a short code example that reproduces it.

## 📄 License

MPL-2.0
