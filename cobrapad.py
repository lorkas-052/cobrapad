import sdl2
import sdl2.ext
import operator
import sdl2.sdlttf as ttf
import sdl2.sdlmixer as mixer
import ctypes 
import random
import os 
import gc 


_daire_cache = {}
_RECT = sdl2.SDL_Rect()   

def _daire_ciz(renderer, r, renk):
    anahtar = (r, renk)
    tex = _daire_cache.get(anahtar)
    if tex is None:
        d = 2 * r + 1
        surf = sdl2.SDL_CreateRGBSurfaceWithFormat(
            0, d, d, 32, sdl2.SDL_PIXELFORMAT_RGBA32)
        c = sdl2.SDL_MapRGBA(surf.contents.format, *renk)
        for y in range(-r, r + 1):
            yarim = int((r*r - y*y) ** 0.5)
            sdl2.SDL_FillRect(surf,
                sdl2.SDL_Rect(r - yarim, r + y, 2*yarim + 1, 1), c)
        tex = sdl2.SDL_CreateTextureFromSurface(renderer.sdlrenderer, surf)
        sdl2.SDL_SetTextureBlendMode(tex, sdl2.SDL_BLENDMODE_BLEND)
        sdl2.SDL_FreeSurface(surf)
        _daire_cache[anahtar] = tex
    return tex
    
def _oval_ciz(renderer, cx, cy, rx, ry, renk):
    sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *renk)
    
    x = 0
    y = ry
    
    rx2 = rx * rx
    ry2 = ry * ry
    two_rx2 = 2 * rx2
    two_ry2 = 2 * ry2
    
    px = 0
    py = two_rx2 * y
    
   
    p = ry2 - (rx2 * ry) + (0.25 * rx2)
    while px < py:
        sdl2.SDL_RenderDrawLine(renderer.sdlrenderer, cx - x, cy + y, cx + x, cy + y)
        sdl2.SDL_RenderDrawLine(renderer.sdlrenderer, cx - x, cy - y, cx + x, cy - y)
        x += 1
        px += two_ry2
        if p < 0:
            p += ry2 + px
        else:
            y -= 1
            py -= two_rx2
            p += ry2 + px - py
    
    
    p = ry2*(x+0.5)*(x+0.5) + rx2*(y-1)*(y-1) - rx2*ry2
    while y >= 0:
        sdl2.SDL_RenderDrawLine(renderer.sdlrenderer, cx - x, cy + y, cx + x, cy + y)
        sdl2.SDL_RenderDrawLine(renderer.sdlrenderer, cx - x, cy - y, cx + x, cy - y)
        y -= 1
        py -= two_rx2
        if p > 0:
            p += rx2 - py
        else:
            x += 1
            px += two_ry2
            p += rx2 - py + px
            
def _polygon_dokusu(renderer, noktalar, renk):
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    ox = int(min(xs) // 1)
    oy = int(min(ys) // 1)
    w = int(max(xs) // 1) - ox + 1
    h = int(max(ys) // 1) - oy + 1
    pts = [(px - ox, py - oy) for px, py in noktalar]
    n = len(pts)

    surf = sdl2.SDL_CreateRGBSurfaceWithFormat(
        0, w, h, 32, sdl2.SDL_PIXELFORMAT_RGBA32)
    c = sdl2.SDL_MapRGBA(surf.contents.format, *renk)

    for y in range(h):
        kes = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                kes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        kes.sort()
        for j in range(0, len(kes) - 1, 2):
            xa = int(kes[j])
            xb = int(kes[j + 1])
            sdl2.SDL_FillRect(surf, sdl2.SDL_Rect(xa, y, xb - xa + 1, 1), c)

    tex = sdl2.SDL_CreateTextureFromSurface(renderer.sdlrenderer, surf)
    sdl2.SDL_SetTextureBlendMode(tex, sdl2.SDL_BLENDMODE_BLEND)
    sdl2.SDL_FreeSurface(surf)
    return tex, ox, oy, w, h

                
def _line_ciz(renderer, x1, y1, x2, y2, w, renk):
    dx, dy = x2 - x1, y2 - y1
    uz = (dx*dx + dy*dy) ** 0.5
    if uz == 0 or w <= 1:
        sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *renk)
        sdl2.SDL_RenderDrawLine(renderer.sdlrenderer, x1, y1, x2, y2)
        return
    nx, ny = -dy / uz * w / 2, dx / uz * w / 2
    noktalar = [(x1+nx, y1+ny), (x2+nx, y2+ny), (x2-nx, y2-ny), (x1-nx, y1-ny)]
    _polygon_ciz(renderer, 0, 0, noktalar, renk)
    
        

    
def _polygon_ciz(renderer, cx, cy, noktalar, renk):
    sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *renk)
    pts = [(cx + nx, cy + ny) for nx, ny in noktalar]
    y_min = int(min(p[1] for p in pts))
    y_max = int(max(p[1] for p in pts))
    for y in range(y_min, y_max + 1):
        kes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                kes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        kes.sort()
        for j in range(0, len(kes) - 1, 2):
            sdl2.SDL_RenderDrawLine(renderer.sdlrenderer, int(kes[j]), y, int(kes[j + 1]), y)



_font_cache = {}

def _yazi_ciz(renderer, nesne, ekran_x, ekran_y):
    if nesne.text is None or str(nesne.text) == "":
        return
    metin = str(nesne.text)

    font_key = (nesne.font, nesne.size)

    if font_key not in _font_cache:
        if not os.path.isfile(nesne.font):
        	raise ValueError("Cobrapad Error: Font could not be loaded.")
        f = ttf.TTF_OpenFont(nesne.font.encode(), nesne.size)
        if not f:
        	raise ValueError("Cobrapad Error: Font could not be loaded.")
        _font_cache[font_key] = f
    font = _font_cache[font_key]
    anahtar = (metin, tuple(nesne.color), nesne.font, nesne.size)
    if getattr(nesne, "_son_yazi", None) != anahtar:
        if hasattr(nesne, "_texture") and nesne._texture:
            sdl2.SDL_DestroyTexture(nesne._texture)
            nesne._texture = None
        renk_sdl = sdl2.SDL_Color(nesne.color[0], nesne.color[1], nesne.color[2], nesne.color[3])
        surface = ttf.TTF_RenderUTF8_Solid(font, metin.encode("utf-8"), renk_sdl)
        if not surface:
            return
        nesne._texture = sdl2.SDL_CreateTextureFromSurface(renderer.sdlrenderer, surface)
        nesne._w, nesne._h = surface.contents.w, surface.contents.h
        sdl2.SDL_FreeSurface(surface)

        nesne._son_yazi = anahtar 

    if nesne.fixed == False:
        dst = sdl2.SDL_Rect(int(ekran_x), int(ekran_y), nesne._w, nesne._h)
    else:
        dst = sdl2.SDL_Rect(int(nesne.x), int(nesne.y), nesne._w, nesne._h)

    sdl2.SDL_RenderCopy(renderer.sdlrenderer, nesne._texture, None, dst)



background_color = (0,0,0,255)

cizim_listesi = []
resim_kutusu = []
kutular = []
button_kutusu = []
stop_kutusu = []
entry_kutusu = []
ekran_hazirmi = False 
ses_hazirmi = False




colors = {
    "red": (255, 0, 0, 255), "green": (0, 255, 0, 255), "blue": (0, 0, 255, 255),
    "white": (255, 255, 255, 255), "black": (0, 0, 0, 255), "yellow": (255, 255, 0, 255),
    "light_red": (255, 102, 102, 255), "dark_red": (139, 0, 0, 255), "crimson": (220, 20, 60, 255),
    "light_green": (144, 238, 144, 255), "dark_green": (0, 100, 0, 255), "lime": (0, 255, 0, 255), "olive": (128, 128, 0, 255),
    "light_blue": (173, 216, 230, 255), "dark_blue": (0, 0, 139, 255), "cyan": (0, 255, 255, 255), "navy": (0, 0, 128, 255), "sky_blue": (135, 206, 235, 255),
    "pink": (255, 192, 203, 255), "dark_pink": (231, 84, 128, 255), "hot_pink": (255, 105, 180, 255), "purple": (128, 0, 128, 255), "magenta": (255, 0, 255, 255), "violet": (238, 130, 238, 255),
    "orange": (255, 165, 0, 255), "gold": (255, 215, 0, 255), "yellow_green": (154, 205, 50, 255),
    "brown": (165, 42, 42, 255), "gray": (128, 128, 128, 255), "dark_gray": (169, 169, 169, 255), "light_gray": (211, 211, 211, 255), "silver": (192, 192, 192, 255),
    "turquoise": (64, 224, 208, 255), "coral": (255, 127, 80, 255), "salmon": (250, 128, 114, 255),

    "teal": (0, 128, 128, 255), "indigo": (75, 0, 130, 255), "khaki": (240, 230, 140, 255),
    "lavender": (230, 230, 250, 255), "maroon": (128, 0, 0, 255), "peach": (255, 218, 185, 255),
    "mint": (189, 252, 201, 255), "azure": (240, 255, 255, 255), "chocolate": (210, 105, 30, 255),
    "ivory": (255, 255, 240, 255), "wheat": (245, 222, 179, 255), "plum": (221, 160, 221, 255),
    "charcoal": (54, 54, 54, 255), "beige": (245, 245, 220, 255), "tan": (210, 180, 140, 255),"dark_cyan": (0, 139, 139, 255), "dark_violet": (148, 0, 211, 255), "dark_orange": (255, 140, 0, 255),
"forest_green": (34, 139, 34, 255), "sea_green": (46, 139, 87, 255), "steel_blue": (70, 130, 180, 255),
"royal_blue": (65, 105, 225, 255), "deep_pink": (255, 20, 147, 255), "orchid": (218, 112, 214, 255),
"tomato": (255, 99, 71, 255), "firebrick": (178, 34, 34, 255), "goldenrod": (218, 165, 32, 255),
"slate_gray": (112, 128, 144, 255), "midnight_blue": (25, 25, 112, 255), "mustard": (255, 219, 88, 255),
"cream": (255, 253, 208, 255)
}
def open_audio(frequency=44100, channels=2, buffer=1024):
    global ses_hazirmi

    sonuc = mixer.Mix_OpenAudio(
        frequency,
        mixer.MIX_DEFAULT_FORMAT,
        channels,
        buffer
    )

    if sonuc != 0:
        hata = mixer.Mix_GetError()
        raise RuntimeError(
            f"Cobrapad Error: Audio could not be initialized: {hata}"
        )

    ses_hazirmi = True
   
	
	
def screen_control(control):
    sdl2.SDL_SetHint(sdl2.SDL_HINT_ORIENTATIONS, control.encode())

def open_screen(*,width=800,height=600,title=None):
		global window,renderer,factory,ekran_hazirmi
		sdl2.ext.init()
		
		sonuc = ttf.TTF_Init()
		if sonuc != 0:
		      hata = sdl2.SDL_GetError()
		      sdl2.ext.quit()
		      raise RuntimeError(f"Cobrapad Error: TTF initialization failed: {hata}")
		
		open_screen.width = width
		open_screen.height = height
		window = sdl2.ext.Window(title,size=(width,height))
		window.show()
		renderer = sdl2.ext.Renderer(window)
		factory = sdl2.ext.SpriteFactory(sdl2.ext.TEXTURE, renderer=renderer)	
		ekran_hazirmi = True 
		
		
class ScreenManager:
	def paint(self,color_name):
		global background_color
		if ekran_hazirmi == False:
			raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
		temiz_renk = color_name.lower().strip().replace(" ", "_")
	
		if temiz_renk in colors:
			background_color = colors.get(temiz_renk, (255, 255, 255))
		
			sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer,*background_color)
		else:
			raise ValueError(f"Cobrapad Error: Invalid color '{color_name}'. "
    "Please use a valid color from the colors list.")


class KareNesnesi:
		def __init__(self,x,y,w,h,color):
			self.tip = "rect"
			self.x = x 
			self.y = y 
			self.w = w
			self.h = h
			self.color= color
			self.z = 1
			self.hitbox_pay = 0 
			self.visible = True
			self._moves_aktif = False
			self._movesby_aktif = False
			self._sdl_rect = sdl2.SDL_Rect(int(x), int(y), int(w), int(h))

		def moves(self, x=0, y=0, speed=0):
			self._moves_x = x
			self._moves_y = y
			self._moves_speed = speed
			self._moves_aktif = True
			self._movesby_aktif = False
		def movesBy(self, x=0, y=0, speed=1):
		  self._moves_aktif = False
		  self._movesby_x = x  
		  self._movesby_y = y
		  self._movesby_speed = speed
		  self._movesby_hedef_x = self.x + x
		  self._movesby_hedef_y = self.y + y
		  self._movesby_aktif = True
			
			
class daireNesnesi:
		def __init__(self,x,y,r,color):
			self.tip = "circle"
			self.x = x
			self.y = y 
			self.r = r
			self.color = color
			self.h = r
			self.w = r
			self.z = 1 
			
			self.visible = True 
			self._moves_aktif = False
			self._movesby_aktif = False  
		def moves(self, x=0, y=0, speed=0):
			self._moves_x = x
			self._moves_y = y
			self._moves_speed = speed
			self._moves_aktif = True
			self._movesby_aktif = False
		def movesBy(self, x=0, y=0, speed=1):
		  self._moves_aktif = False
		  self._movesby_x = x  
		  self._movesby_y = y
		  self._movesby_speed = speed
		  self._movesby_hedef_x = self.x + x
		  self._movesby_hedef_y = self.y + y
		  self._movesby_aktif = True
				
class ovalNesnesi:
		def __init__(self,x,y,w,h,color):
			self.tip = "oval"
			self.x = x 
			self.y = y 
			self.w = w 
			self.h = h
			self.color = color
			self.z = 1 
			self.visible = True 
			self._moves_aktif = False
			self._movesby_aktif = False  
		def moves(self, x=0, y=0, speed=0):
			self._moves_x = x
			self._moves_y = y
			self._moves_speed = speed
			self._moves_aktif = True
			self._movesby_aktif = False
		def movesBy(self, x=0, y=0, speed=1):
		  self._moves_aktif = False
		  self._movesby_x = x  
		  self._movesby_y = y
		  self._movesby_speed = speed
		  self._movesby_hedef_x = self.x + x
		  self._movesby_hedef_y = self.y + y
		  self._movesby_aktif = True
				
class lineNesnesi:
		def __init__(self,x,y,x2,y2,w,color):
			self.tip = "line"
			self.x = x
			self.y = y 
			self.x2 = x2
			self.y2= y2
			self.w = w
			self.color = color
			self.z = 1
			self.visible = True 
			self._moves_aktif = False
			self._movesby_aktif = False
		def moves(self, x=0, y=0, speed=0):
			self._moves_x = x
			self._moves_y = y
			self._moves_speed = speed
			self._moves_aktif = True
			self._movesby_aktif = False
		def movesBy(self, x=0, y=0, speed=1):
		  self._moves_aktif = False
		  self._movesby_x = x  
		  self._movesby_y = y
		  self._movesby_speed = speed
		  self._movesby_hedef_x = self.x + x
		  self._movesby_hedef_y = self.y + y
		  self._movesby_aktif = True
				

				
class polygonNesnesi:
	def __init__(self,x,y,point,color):
		self.tip = "polygon"
		self.x = x 
		self.y = y 
		self.point = point
		self.color = color
		self.z = 1
		self.visible = True 
		self._moves_aktif = False
		self._movesby_aktif = False  
	def moves(self, x=0, y=0, speed=0):
		self._moves_x = x
		self._moves_y = y
		self._moves_speed = speed
		self._moves_aktif = True
		self._movesby_aktif = False
	def movesBy(self, x=0, y=0, speed=1):
		  self._moves_aktif = False
		  self._movesby_x = x  
		  self._movesby_y = y
		  self._movesby_speed = speed
		  self._movesby_hedef_x = self.x + x
		  self._movesby_hedef_y = self.y + y
		  self._movesby_aktif = True
		
class yaziNesnesi:
		def __init__(self,text,x,y,size,color,font,fixed=True):
			self.tip = "text"
			self.text = text
			self.x = x 
			self.y = y 
			self.size = size 
			self.color = color
			self.font = font
			self.z = 1
			self.hitbox_pay = 0 
			self.visible = True 
			self._w = 0
			self._h = 0
			self.fixed = fixed
			self._moves_aktif = False
			self._movesby_aktif = False
		def moves(self, x=0, y=0, speed=0):
		      self._moves_x = x
		      self._moves_y = y
		      self._moves_speed = speed
		      self._moves_aktif = True
		      self._movesby_aktif = False
		def movesBy(self, x=0, y=0, speed=1):
		  	self._moves_aktif = False
		  	self._movesby_x = x
		  	self._movesby_y = y
		  	self._movesby_speed = speed
		  	self._movesby_hedef_x = self.x + x
		  	self._movesby_hedef_y = self.y + y 
		  	self._movesby_aktif = True
			
class buttonNesnesi:
		def __init__(self,article,onclick,mouseoverbutton,mouseleave):
			self.article = article
			self.onclick = onclick 
			self.mouseoverbutton = mouseoverbutton
			self.mouseleave = mouseleave
			self.button_uzerindemi = False 
			
			

			
		
class ResimNesnesi:
	def __init__(self,background):
		self.background = background
		self.surface = factory.from_image(background)
		self.z = 0
		self.visible = True 
		

_resim_cache = {}

class ResimNesnesi2:
    def __init__(self, picture, fixed=False):
        self.tip = "image"
        self._picture = None
        self.surface = None
        self.picture = picture      
        self.visible = True
        self._moves_aktif = False
        self._movesby_aktif = False
        self.x = 0
        self.y = 0
        self.w = 0
        self.h = 0
        self.z = 1
        self.hitbox_pay = 0
        self.fixed = fixed

    @property
    def picture(self):
        return self._picture

    @picture.setter
    def picture(self, yeni):
        self._picture = yeni
        s = _resim_cache.get(yeni)
        if not os.path.isfile(yeni):
        	raise ValueError(f"Cobrapad Error: Could not load image '{yeni}'. "
    "Check whether the file exists and is a valid image")
        if s is None:
            s = factory.from_image(yeni)
            _resim_cache[yeni] = s
        self.surface = s


    def place(self, x, y, w, h):
        if ekran_hazirmi == False:
            raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        if self not in kutular:
            kutular.append(self)
        return self
    def moves(self, x=0, y=0, speed=0):
        self._moves_x = x
        self._moves_y = y
        self._moves_speed = speed
        self._moves_aktif = True
        self._movesby_aktif = False
    def movesBy(self, x=0, y=0, speed=1):
    	self._moves_aktif = False
    	self._movesby_x = x
    	self._movesby_y = y
    	self._movesby_speed = speed
    	self._movesby_hedef_x = self.x + x
    	self._movesby_hedef_y = self.y + y   
    	self._movesby_aktif = True
    
    	
class animasyonNesnesi:
	def __init__(self,*animation,frame_speed,current_frame,x,y,w,h,fixed=False):
		self.animation = [factory.from_image(resim) for resim in animation] 
		self.frame_speed = frame_speed
		self.frame_delay = 1000/frame_speed
		self.current_frame = current_frame
		self.tip = "animation"
		self.x = x 
		self.y = y 
		self.w = w 
		self.h = h 
		self.z = 1
		self.hitbox_pay = 0 
		self.fixed = fixed 
		self.last = sdl2.SDL_GetTicks()
		self._moves_aktif = False
		self._movesby_aktif = False
		self.visible = True 

	def moves(self, x=0, y=0, speed=0):
		self._moves_x = x
		self._moves_y = y
		self._moves_speed = speed
		self._moves_aktif = True
		self._movesby_aktif = False

	def movesBy(self, x=0, y=0, speed=1):
		self._moves_aktif = False
		self._movesby_x = x
		self._movesby_y = y
		self._movesby_speed = speed
		self._movesby_hedef_x = self.x + x
		self._movesby_hedef_y = self.y + y
		self._movesby_aktif = True
		
		
class stopNesnesi:
	def __init__(self,sure,function):
		self.sure = sure 
		self.function = function
		self.fonksiyon_calisti = False
		
		


	
class entryNesnesi:
	def __init__(self,text,font,font_size,placeholder,fixed=True):
		self.text = text
		self.placeholder = placeholder
		self.font = font
		self.visible = True
		self.font_size = font_size 
		self.x = 0
		self.y = 0
		self.w = 0
		self.h = 0
		self.z = 1
		self.active = False
		self.tiklanma_varmi = False 
		self.fixed = fixed 
		self._tex = None
		self._son = None
		self._tw = 0
		self._th = 0
		self._ph_tex = None
		self._ph_w = 0
		self._ph_h = 0
	def place(self,x,y,w,h,color1,color2):
		self.x = x
		self.y = y
		self.w = w
		self.h = h
		self.color1 = colors[color1.lower().strip().replace(" ", "_")]
		self.color2 = colors[color2.lower().strip().replace(" ", "_")]

class kameraNesnesi:
    def __init__(self, camera_x, camera_y):
        self.camera_x = camera_x
        self.camera_y = camera_y
        self.shake_x = 0
        self.shake_y = 0

        self.move_camera_aktif = False
        self.move_speed = 5
        self.hedef_x = camera_x
        self.hedef_y = camera_y

        self.follow_aktif = False
        self.follow_speed = 0.1
        self.character = None 

        self.shake_aktif = False
        self.shaking = 0
        self.duration = 0
        self.baslangic_zamani = 0
        self.son_shake = 0
        self.son_zaman = sdl2.SDL_GetTicks()

    def move_camera(self, x=0, y=0, speed=5):
        self.follow_aktif = False                    
        if speed <= 0:
            speed = 5                                
        self.move_speed = speed
        
        bx = self.hedef_x if self.move_camera_aktif else self.camera_x
        by = self.hedef_y if self.move_camera_aktif else self.camera_y
        self.hedef_x = bx + x
        self.hedef_y = by + y
        self.move_camera_aktif = True

    def follow(self, character, speed=0.1):
        self.move_camera_aktif = False
        self.character = character
        self.follow_speed = max(0.01, min(1, speed))   
        self.follow_aktif = True

    def unfollow(self):
        self.follow_aktif = False
        self.character = None

    def screen_shake(self, shaking=0, duration=0):
        if duration <= 0 or shaking <= 0:
            return
        self.shaking = shaking
        self.duration = duration
        self.baslangic_zamani = sdl2.SDL_GetTicks()
        self.shake_aktif = True

    def update(self):
        simdi = sdl2.SDL_GetTicks()
        k = min((simdi - self.son_zaman) / 1000 * 60, 3)
        self.son_zaman = simdi

        if self.move_camera_aktif:
            adim = self.move_speed * k
            fx = self.hedef_x - self.camera_x
            fy = self.hedef_y - self.camera_y
            mesafe = (fx * fx + fy * fy) ** 0.5
            if mesafe <= adim:
                self.camera_x = self.hedef_x
                self.camera_y = self.hedef_y
                self.move_camera_aktif = False
            else:
                self.camera_x += fx / mesafe * adim   
                self.camera_y += fy / mesafe * adim

        if self.follow_aktif and self.character is not None:
            n = self.character
            if n.tip in ("circle", "oval"):
                cx, cy = n.x, n.y
            else:
                cx = n.x + getattr(n, "w", 0) / 2
                cy = n.y + getattr(n, "h", 0) / 2
            hedef_x = cx - open_screen.width / 2
            hedef_y = cy - open_screen.height / 2
            oran = 1 - (1 - self.follow_speed) ** k
            self.camera_x += (hedef_x - self.camera_x) * oran
            self.camera_y += (hedef_y - self.camera_y) * oran

        if self.shake_aktif:
            gecen = simdi - self.baslangic_zamani
            if gecen >= self.duration:
                self.shake_x = 0
                self.shake_y = 0
                self.shake_aktif = False
            elif simdi - self.son_shake >= 16:
                self.son_shake = simdi
                guc = int(self.shaking * (1 - gecen / self.duration))
                self.shake_x = random.randint(-guc, guc)
                self.shake_y = random.randint(-guc, guc)
					
				

				
					
					
					
				
					
				
				
		
		


			
class DrawManager:
		def Rect(self,x,y,w,h,color):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			temiz_renk = color.lower().strip().replace(" ", "_")
			rgb_renk = colors[temiz_renk]
			nesne = KareNesnesi(x,y,w,h,rgb_renk)
			cizim_listesi.append(nesne)
			return nesne 
		def Circle(self,x,y,r,color):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			temiz_renk = color.lower().strip().replace(" ", "_")
			rgb_renk = colors[temiz_renk]
			nesne = daireNesnesi(x,y,r,rgb_renk)
			cizim_listesi.append(nesne)
			return nesne
		def Oval(self,x,y,w,h,color):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			temiz_renk = color.lower().strip().replace(" ", "_")
			rgb_renk = colors[temiz_renk]
			nesne = ovalNesnesi(x,y,w,h,rgb_renk)
			cizim_listesi.append(nesne)
			return nesne 
		def Line(self,x,y,x2,y2,w,color):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			temiz_renk = color.lower().strip().replace(" ", "_")
			rgb_renk = colors[temiz_renk]
			nesne = lineNesnesi(x,y,x2,y2,w,rgb_renk)
			cizim_listesi.append(nesne)
			return nesne 
		def Polygon(self,x,y,point,color):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			temiz_renk = color.lower().strip().replace(" ", "_")
			rgb_renk = colors[temiz_renk]
			nesne = polygonNesnesi(x,y,point,rgb_renk)
			cizim_listesi.append(nesne)
			return nesne 
		

class DisplayManager:
		def text(self,text,x,y,size,color,font,fixed=True):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			if not font:
				raise ValueError("Cobrapad Error: Font type is missing; please provide a valid font path.")
			if text is None:
				return 
			temiz_renk = color.lower().strip().replace(" ", "_")
			rgb_renk = colors[temiz_renk]
			nesne = yaziNesnesi(text,x,y,size,rgb_renk,font,fixed)
			kutular.append(nesne)
			return nesne 
			
			

			
			
class AddManager:
		def background(self,background):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			if not background:
				raise ValueError(f"Cobrapad Error: Could not load image '{background}'. "
    "Check whether the file exists and is a valid image")
			if not os.path.isfile(background):
				raise ValueError(f"Cobrapad Error: Could not load image '{background}'. "
    "Check whether the file exists and is a valid image")
			nesne = ResimNesnesi(background)
			resim_kutusu.append(nesne)
			return nesne 
			
		def image(self,picture,fixed=False):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			if not picture:
				raise ValueError(f"Cobrapad Error: Could not load image '{picture}'. "
    "Check whether the file exists and is a valid image")
			if not os.path.isfile(picture):
				raise ValueError(f"Cobrapad Error: Could not load image '{picture}'. "
    "Check whether the file exists and is a valid image")
			
			nesne = ResimNesnesi2(picture,fixed)
			return nesne 
			
				
			
			
		def audio(self,audio1):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			if not os.path.isfile(audio1):
				raise ValueError(f"Cobrapad Error: Could not load audio '{audio1}'. ""Check whether the file exists and is a valid audio file.")
			if ses_hazirmi == False:
				raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
			a = mixer.Mix_LoadWAV(audio1.encode())
			if not a:
				raise ValueError("Cobrapad Error: audio not loaded")
			
			return a 
			
			
		def music(self, music1):
			if ekran_hazirmi == False:
				raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
			if ses_hazirmi == False:
				raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
			m =mixer.Mix_LoadMUS(music1.encode())
			if not m:
				raise ValueError("Cobrapad Error: audio not loaded")
			if not os.path.isfile(music1):
				raise ValueError(f"Cobrapad Error: Could not load music '{music1}'. " "Check whether the file exists and is a valid music file.")
			return m 
			
			
tuslar = {"a": sdl2.SDLK_a, "b": sdl2.SDLK_b, "c": sdl2.SDLK_c, "d": sdl2.SDLK_d, "e": sdl2.SDLK_e, "f": sdl2.SDLK_f, "g": sdl2.SDLK_g, "h": sdl2.SDLK_h, "i": sdl2.SDLK_i, "j": sdl2.SDLK_j, "k": sdl2.SDLK_k, "l": sdl2.SDLK_l, "m": sdl2.SDLK_m, "n": sdl2.SDLK_n, "o": sdl2.SDLK_o, "p": sdl2.SDLK_p, "q": sdl2.SDLK_q, "r": sdl2.SDLK_r, "s": sdl2.SDLK_s, "t": sdl2.SDLK_t, "u": sdl2.SDLK_u, "v": sdl2.SDLK_v, "w": sdl2.SDLK_w, "x": sdl2.SDLK_x, "y": sdl2.SDLK_y, "z": sdl2.SDLK_z, "space": sdl2.SDLK_SPACE, "esc": sdl2.SDLK_ESCAPE, "tab": sdl2.SDLK_TAB, "enter": sdl2.SDLK_RETURN, "shift": sdl2.SDLK_LSHIFT, "0": sdl2.SDLK_0, "1": sdl2.SDLK_1, "2": sdl2.SDLK_2, "3": sdl2.SDLK_3, "4": sdl2.SDLK_4, "5": sdl2.SDLK_5, "6": sdl2.SDLK_6, "7": sdl2.SDLK_7, "8": sdl2.SDLK_8, "9": sdl2.SDLK_9,"up":sdl2.SDLK_UP,"down":sdl2.SDLK_DOWN,"left":sdl2.SDLK_LEFT,"right":sdl2.SDLK_RIGHT,"backspace":sdl2.SDLK_BACKSPACE,"delete":sdl2.SDLK_DELETE,"ctrl":sdl2.SDLK_LCTRL,"f1":sdl2.SDLK_F1,"f2": sdl2.SDLK_F2, "f3": sdl2.SDLK_F3,"left_shift": sdl2.SDLK_LSHIFT,
"right_shift": sdl2.SDLK_RSHIFT,
"left_ctrl": sdl2.SDLK_LCTRL,
"right_ctrl": sdl2.SDLK_RCTRL,"f4": sdl2.SDLK_F4,
"f5": sdl2.SDLK_F5,"f12": sdl2.SDLK_F12,"f10": sdl2.SDLK_F10,
"f11": sdl2.SDLK_F11}

			
class KeysManager:
    def pressed(self,key1):
        if key1 in tuslar:
            durum = sdl2.SDL_GetKeyboardState(None)
            return bool(durum[sdl2.SDL_GetScancodeFromKey(tuslar[key1])])
        return False
			
			

def play_audio(auido1,channel=-1,loops=0):
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	if ses_hazirmi == False:
		raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
	mixer.Mix_PlayChannel(channel, auido1, loops)
	
def play_music(music1,loops=-1):
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	if ses_hazirmi == False:
		raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
	mixer.Mix_PlayMusic(music1, loops)
	
def stop_audio(channel):
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	if ses_hazirmi == False:
		raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
	mixer.Mix_HaltChannel(channel)
	
	
def stop_music():
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	if ses_hazirmi == False:
		raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
	mixer.Mix_HaltMusic()
	
	
def set_audio_level(channel,level):
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	if ses_hazirmi == False:
		raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
	mixer.Mix_Volume(channel, level)

	
def set_music_level(level):
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	if ses_hazirmi == False:
		raise ValueError("Cobrapad Error: Audio has not been initialized yet; call open_audio() first.")
	mixer.Mix_VolumeMusic(level)


			
			
def buttonCreate(article,onclick=None,mouseoverbutton=None,mouseleave= None):
		if ekran_hazirmi == False:
			raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
		if getattr(article, "tip", None) not in ("rect", "oval", "circle", "image", "animation", "text"):
		      raise ValueError("Cobrapad Error: It is not compatible with this type of button.")
        
		nesne1 = buttonNesnesi(article,onclick,mouseoverbutton,mouseleave)
		button_kutusu.append(nesne1)
		return nesne1
		
		
def _kenar_kare_kesisir(x1, y1, x2, y2, rx, ry, rw, rh):
    t0, t1 = 0.0, 1.0
    dx, dy = x2 - x1, y2 - y1
    for p, q in ((-dx, x1 - rx), (dx, rx + rw - x1),
                 (-dy, y1 - ry), (dy, ry + rh - y1)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return True
		
def _kare_ucgen_carpisma(k, p):
    pts = [(p.x + nx, p.y + ny) for nx, ny in p.point]

    if len(pts) < 3:
        return False

    def nokta_icinde(px, py):
        inside = False
        j = len(pts) - 1

        for i in range(len(pts)):
            xi, yi = pts[i]
            xj, yj = pts[j]

            if (yi > py) != (yj > py):
                kesim_x = (xj - xi) * (py - yi) / (yj - yi) + xi

                if px < kesim_x:
                    inside = not inside

            j = i

        return inside

    for px, py in pts:
        if k.x <= px <= k.x + k.w and k.y <= py <= k.y + k.h:
            return True

    for px, py in [
        (k.x, k.y),
        (k.x + k.w, k.y),
        (k.x + k.w, k.y + k.h),
        (k.x, k.y + k.h)
    ]:
        if nokta_icinde(px, py):
            return True

    
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        if _kenar_kare_kesisir(x1, y1, x2, y2, k.x, k.y, k.w, k.h):
            return True

    return False
    
def _daire_polygon_carpisma(d, p):
    pts = [(p.x + nx, p.y + ny) for nx, ny in p.point]

    if len(pts) < 3:
        return False

    cx, cy, r = d.x, d.y, d.r

    def nokta_icinde(px, py):
        inside = False
        j = len(pts) - 1

        for i in range(len(pts)):
            xi, yi = pts[i]
            xj, yj = pts[j]

            if (yi > py) != (yj > py):
                kesim_x = (xj - xi) * (py - yi) / (yj - yi) + xi

                if px < kesim_x:
                    inside = not inside

            j = i

        return inside

    if nokta_icinde(cx, cy):
        return True

    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]

        abx, aby = x2 - x1, y2 - y1
        apx, apy = cx - x1, cy - y1

        ab2 = abx * abx + aby * aby

        if ab2 == 0:
            mesafe2 = apx * apx + apy * apy
        else:
            t = max(0, min(1, (apx * abx + apy * aby) / ab2))
            qx = x1 + t * abx
            qy = y1 + t * aby

            dx = cx - qx
            dy = cy - qy
            mesafe2 = dx * dx + dy * dy

        if mesafe2 <= r * r:
            return True

    return False
    
def _polygon_polygon_carpisma(p1, p2):
    def get_axes(pts):
        axes = []
        for i in range(len(pts)):
            p1_ = pts[i]
            p2_ = pts[(i + 1) % len(pts)]
            edge = (p2_[0] - p1_[0], p2_[1] - p1_[1])
            normal = (-edge[1], edge[0])  
            length = (normal[0]**2 + normal[1]**2)**0.5
            if length > 0:
                axes.append((normal[0]/length, normal[1]/length))
        return axes

    def project(pts, axis):
        min_p = max_p = pts[0][0]*axis[0] + pts[0][1]*axis[1]
        for x, y in pts[1:]:
            proj = x*axis[0] + y*axis[1]
            if proj < min_p: min_p = proj
            if proj > max_p: max_p = proj
        return min_p, max_p

    pts1 = [(p1.x + nx, p1.y + ny) for nx, ny in p1.point]
    pts2 = [(p2.x + nx, p2.y + ny) for nx, ny in p2.point]

    axes = get_axes(pts1) + get_axes(pts2)

    for axis in axes:
        min1, max1 = project(pts1, axis)
        min2, max2 = project(pts2, axis)
        if max1 < min2 or max2 < min1:
            return False  
    return True
    
def _oval_polygon_carpisma(o, p):
    pts = [(p.x + nx, p.y + ny) for nx, ny in p.point]

    if len(pts) < 3:
        return False
    if o.w <= 0 or o.h <= 0:
    	return False

    def oval_icinde(px, py):
        return ((px - o.x) / o.w) ** 2 + ((py - o.y) / o.h) ** 2 <= 1

    def poligon_icinde(px, py):
        inside = False
        j = len(pts) - 1
        for i in range(len(pts)):
            xi, yi = pts[i]
            xj, yj = pts[j]
            if (yi > py) != (yj > py):
                kesim_x = (xj - xi) * (py - yi) / (yj - yi) + xi
                if px < kesim_x:
                    inside = not inside
            j = i
        return inside

    
    if poligon_icinde(o.x, o.y):
        return True

    
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        uzunluk = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        adim = int(uzunluk / 2) + 1
        for j in range(adim + 1):
            t = j / adim
            if oval_icinde(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t):
                return True

    return False
		
		
def collide(object1, object2):
    nesne1 = object1
    nesne2 = object2
    KUTU = ("rect", "image", "animation")
    if ekran_hazirmi == False:
        raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")

    if nesne1.tip in KUTU and nesne2.tip in KUTU:
        p1= nesne1.hitbox_pay 
        p2 = nesne2.hitbox_pay
        kutu1 = sdl2.SDL_Rect(int(nesne1.x+p1), int(nesne1.y+p1), int(nesne1.w-2*p1), int(nesne1.h-2*p1))
        kutu2 = sdl2.SDL_Rect(int(nesne2.x+p2), int(nesne2.y+p2), int(nesne2.w-2*p2), int(nesne2.h-2*p2))
        return bool(sdl2.SDL_HasIntersection(kutu1, kutu2))

    elif nesne1.tip == "circle" and nesne2.tip == "circle":
        dx = int(nesne1.x) - int(nesne2.x)
        dy = int(nesne1.y) - int(nesne2.y)
        yaricap = int(nesne1.r) + int(nesne2.r)
        return (dx * dx) + (dy * dy) <= yaricap * yaricap

    elif (nesne1.tip in KUTU and nesne2.tip == "circle") or \
         (nesne2.tip in KUTU and nesne1.tip == "circle"):
        k = nesne1 if nesne1.tip in KUTU else nesne2
        d = nesne1 if nesne1.tip == "circle" else nesne2
        yx = max(k.x, min(d.x, k.x + k.w))
        yy = max(k.y, min(d.y, k.y + k.h))
        return (d.x - yx) ** 2 + (d.y - yy) ** 2 <= d.r ** 2

    elif (nesne1.tip in KUTU and nesne2.tip == "polygon") or \
         (nesne2.tip in KUTU and nesne1.tip == "polygon"):
        k = nesne1 if nesne1.tip in KUTU else nesne2
        p = nesne1 if nesne1.tip == "polygon" else nesne2
        return _kare_ucgen_carpisma(k, p)

    elif {nesne1.tip, nesne2.tip} == {"circle", "polygon"}:
        d = nesne1 if nesne1.tip == "circle" else nesne2
        p = nesne1 if nesne1.tip == "polygon" else nesne2
        return _daire_polygon_carpisma(d, p)

    elif nesne1.tip == "oval" and nesne2.tip == "oval":
        dx = nesne1.x - nesne2.x
        dy = nesne1.y - nesne2.y
        rx = nesne1.w + nesne2.w
        ry = nesne1.h + nesne2.h
        if rx == 0 or ry == 0:
            return False
        return (dx / rx) ** 2 + (dy / ry) ** 2 <= 1

    elif {nesne1.tip, nesne2.tip} == {"oval", "circle"}:
        o = nesne1 if nesne1.tip == "oval" else nesne2
        c = nesne1 if nesne1.tip == "circle" else nesne2
        dx = (c.x - o.x) / o.w
        dy = (c.y - o.y) / o.h
        r = c.r / min(o.w, o.h)
        return dx * dx + dy * dy <= (1 + r) ** 2

    elif (nesne1.tip in KUTU and nesne2.tip == "oval") or \
         (nesne2.tip in KUTU and nesne1.tip == "oval"):
        k = nesne1 if nesne1.tip in KUTU else nesne2
        o = nesne1 if nesne1.tip == "oval" else nesne2
        closest_x = max(k.x, min(o.x, k.x + k.w))
        closest_y = max(k.y, min(o.y, k.y + k.h))
        dx = (closest_x - o.x) / o.w
        dy = (closest_y - o.y) / o.h
        return dx * dx + dy * dy <= 1

    elif nesne1.tip == "polygon" and nesne2.tip == "polygon":
        return _polygon_polygon_carpisma(nesne1, nesne2)

    elif {nesne1.tip, nesne2.tip} == {"oval", "polygon"}:
        o = nesne1 if nesne1.tip == "oval" else nesne2
        p = nesne1 if nesne1.tip == "polygon" else nesne2
        return _oval_polygon_carpisma(o, p)

    else:
        raise ValueError("Cobrapad Error:This type is not available in collide()")
        
        
def animationCreate(*animation, frame_speed=30, current_frame=0, x=0, y=0, w=100, h=100, fixed=False):
		if ekran_hazirmi == False:
			raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
		if frame_speed <= 0:
			raise ValueError("Cobrapad Error: frame_speed must be greater than 0.")
		if not animation:
			raise ValueError("Cobrapad Error: animation list is empty")
		for resim in animation:
		    if not os.path.isfile(resim):
		    	raise FileNotFoundError(f"Cobrapad Error: Could not load image '{resim}'.")
		
		nesne = animasyonNesnesi(*animation, frame_speed=frame_speed, current_frame=current_frame, x=x, y=y, w=w, h=h,fixed=fixed)
		kutular.append(nesne)
		return nesne 

		
		
	
       
    
def entryCreate(font,font_size=10,text="",placeholder="",fixed=True):
        	if ekran_hazirmi == False:
        		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
        	if not os.path.isfile(font):
        		raise ValueError(f"Cobrapad Error: Font could not be loaded.{font}")
        	if font_size <= 0:
        	    raise ValueError("Cobrapad Error: Font size must be greater than 0.")
        	nesne = entryNesnesi(text, font, font_size, placeholder,fixed)
        	entry_kutusu.append(nesne)
        	return nesne 
						
aktif_camera = None 						
						
def cameraCreate(camera_x,camera_y):
		global aktif_camera
		if ekran_hazirmi == False:
			raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
		aktif_camera = kameraNesnesi(camera_x,camera_y)
		return aktif_camera
				
				
				
def stop(sure,function):
    if ekran_hazirmi == False:
        raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
    hedef=sdl2.SDL_GetTicks() + sure
    nesne = stopNesnesi(hedef,function)
    stop_kutusu.append(nesne)
    return nesne

		
_kare_suresi = 1000 / 60   

def fps(hedef=60):
    global _kare_suresi
    if ekran_hazirmi == False:
        raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
    if hedef is None:
        _kare_suresi = 0          
        return
    if hedef <= 0:
        raise ValueError("Cobrapad Error: FPS must be greater than 0.")
    _kare_suresi = 1000 / hedef
				
			
def clearScreen():
    global aktif_camera,mouse_click
    if ekran_hazirmi == False:
        raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
    for n in kutular + entry_kutusu+cizim_listesi:
        for ad in ("_texture", "_tex", "_ph_tex"):
            if getattr(n, ad, None):
                sdl2.SDL_DestroyTexture(getattr(n, ad))
                setattr(n, ad, None)
                n._son_yazi = None
                n._anahtar = None
                n._son = None
                
    for liste in (cizim_listesi, resim_kutusu, kutular, button_kutusu, entry_kutusu, stop_kutusu):
        liste.clear()
    aktif_camera = None 
    mouse_click = None
    sdl2.SDL_StopTextInput()
	
	
	

def delete(article1):
    if ekran_hazirmi == False:
        raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")

    for ad in ("_texture", "_tex", "_ph_tex"):
        if getattr(article1, ad, None):
            sdl2.SDL_DestroyTexture(getattr(article1, ad))
            setattr(article1, ad, None)

    for liste in (cizim_listesi, resim_kutusu, kutular, entry_kutusu, stop_kutusu):
        if article1 in liste:
            liste.remove(article1)

    button_kutusu[:] = [b for b in button_kutusu if b.article is not article1]

    if hasattr(article1, "active"):
        article1.active = False
        if not any(e.active for e in entry_kutusu):
            sdl2.SDL_StopTextInput()
        	
        	
        	
def openTextinput():
       sdl2.SDL_StartTextInput()
       
def closeTextinput():
       sdl2.SDL_StopTextInput()
       
       
def close():
    global ekran_hazirmi, ses_hazirmi, window, renderer

    if ses_hazirmi:
        mixer.Mix_HaltChannel(-1)
        mixer.Mix_HaltMusic()
        mixer.Mix_CloseAudio()
        ses_hazirmi = False

    if ekran_hazirmi:
        for n in kutular + entry_kutusu + cizim_listesi:
            for ad in ("_texture", "_tex", "_ph_tex"):
                t = getattr(n, ad, None)
                if t:
                    sdl2.SDL_DestroyTexture(t)
                    setattr(n, ad, None)
        for t in _daire_cache.values():
            sdl2.SDL_DestroyTexture(t)
        _daire_cache.clear()
        _resim_cache.clear()
        for f in _font_cache.values():
            if f:
                ttf.TTF_CloseFont(f)
        _font_cache.clear()
        for liste in (cizim_listesi, resim_kutusu, kutular,
                      button_kutusu, entry_kutusu, stop_kutusu):
            liste.clear()
        gc.collect()   

        renderer.destroy()
        window.close()
        window = None
        renderer = None
        ttf.TTF_Quit()
        sdl2.ext.quit()
        ekran_hazirmi = False
    import sys
    sys.exit()

   


       
       
			
			
def hide(article1):
		if ekran_hazirmi == False:
			raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
		article1.visible = False 
		
		if article1 in entry_kutusu:
			article1.active = False
			if not any(e.active for e in entry_kutusu):
				sdl2.SDL_StopTextInput()
		
				
def show(article1):
		if ekran_hazirmi == False:
			raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
		article1.visible = True 
		
def get_color(name):
    return colors[name.lower().strip().replace(" ", "_")]
		
mouse_click =None 


def onMouseClick(function):
	if ekran_hazirmi == False:
		raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	global mouse_click
	mouse_click = function
	
	

tiklanan_varmi = False

	
def run(callback=None):
	global son_tus,tiklanan_varmi 
	running = True
	son_tus = None
	onceki_zaman = sdl2.SDL_GetTicks()
	while running:
	       start = sdl2.SDL_GetTicks()
	       simdiki_zaman = sdl2.SDL_GetTicks()
	       dt = min((simdiki_zaman - onceki_zaman) / 1000, 0.05)
	       onceki_zaman = simdiki_zaman
	       if ekran_hazirmi == False:
	       	raise ValueError("Cobrapad Error: open_screen() has not been called yet; call open_screen() first.")
	       if aktif_camera is not None:
	       	aktif_camera.update()
	       for event in sdl2.ext.get_events():
	           if event.type == sdl2.SDL_QUIT:
	           	running = False
	           if event.type == sdl2.SDL_KEYDOWN:
	           	son_tus = event.key.keysym.sym
	           if event.type == sdl2.SDL_KEYUP:
	                   if son_tus == event.key.keysym.sym:
	                       son_tus = None
	           if (event.type == sdl2.SDL_KEYDOWN
	           and event.key.keysym.sym == sdl2.SDLK_BACKSPACE):
	           	for e in entry_kutusu:
	           		if e.active:
	           			e.text = e.text[:-1]
	           
    
	      
	           if event.type == sdl2.SDL_MOUSEBUTTONDOWN:
	           	mouseX, mouseY = event.button.x, event.button.y
	           	
	           	if aktif_camera is not None:
	           		mouseX += aktif_camera.camera_x - aktif_camera.shake_x
	           		mouseY += aktif_camera.camera_y - aktif_camera.shake_y
	           	if mouse_click:
	           		mouse_click(mouseX, mouseY)
	           for e in entry_kutusu:
	           	if e.visible:
	           		
	           		if event.type == sdl2.SDL_MOUSEBUTTONDOWN:
	           			mouse_x,mouse_y= event.button.x,event.button.y
	           			if (not e.fixed) and aktif_camera is not None:
	           				mouse_x += aktif_camera.camera_x - aktif_camera.shake_x
	           				mouse_y += aktif_camera.camera_y - aktif_camera.shake_y

	           			if (e.x <= mouse_x <= e.x + e.w and e.y <= mouse_y <= e.y + e.h):
	           				e.active = True
	           				e.tiklanma_varmi = True 
	           				tiklanan_varmi = True 
	           				
	           				
	           			else:
	           				e.active = False
	           				e.tiklanma_varmi = False
	           				tiklanan_varmi = False  
	           				
	           
	           		elif e.active and event.type ==sdl2.SDL_TEXTINPUT:
	           		     yeni_harf = event.text.text.decode('utf-8')
	           		     e.text += yeni_harf
	           if event.type == sdl2.SDL_MOUSEBUTTONDOWN:
	              if any(e.active for e in entry_kutusu):
	                  sdl2.SDL_StartTextInput()
	              else:
	                sdl2.SDL_StopTextInput()
	           		   
	           		     	
	           		
	           
	           for b in list(button_kutusu):
	           	if b not in button_kutusu:
	           	    continue
	           	if b.article.visible:
	           			if event.type == sdl2.SDL_MOUSEBUTTONUP:
	           				mx, my = event.button.x,event.button.y
	           				fixed = getattr(b.article, "fixed", False)
	           				if (not fixed) and aktif_camera is not None:
	           					mx += aktif_camera.camera_x - aktif_camera.shake_x
	           					my += aktif_camera.camera_y - aktif_camera.shake_y

	           				if b.article.tip == "rect":
	           				 	if (b.article.x <=mx <=b.article.x + b.article.w and b.article.y <=my <b.article.y + b.article.h):
	           				 		if b.onclick:
	           				 			b.onclick()
	           				elif b.article.tip == "oval":
	           				 		if ((mx - b.article.x) / b.article.w) ** 2 + ((my - b.article.y) / b.article.h) ** 2 <= 1:
	           				 			if b.onclick:
	           				 				b.onclick()
	           				elif b.article.tip == "circle":
	           				 	mesafe = ((mx - b.article.x) ** 2 + (my - b.article.y) ** 2) ** 0.5
	           				 	if mesafe <= b.article.r:
	           				 		if b.onclick:
	           				 			b.onclick()
	           				elif b.article.tip in ["image", "animation"]:
	           				 	if (b.article.x <=mx <=b.article.x + b.article.w and b.article.y <=my <=b.article.y + b.article.h):
	           				 		if b.onclick:
	           				 			b.onclick()
	           				elif b.article.tip == "text":
	           				         if (b.article.x <= mx <= b.article.x + b.article._w and b.article.y <= my <= b.article.y + b.article._h):
	           				             if b.onclick:
	           				                 b.onclick()
	           				 
	           				
	           				 	
	       fx = ctypes.c_int(0)
	       fy = ctypes.c_int(0)
	       maske = sdl2.SDL_GetMouseState(ctypes.byref(fx), ctypes.byref(fy))
	       
	       
	       


	       for b in list(button_kutusu):
	           if b not in button_kutusu:
	               continue 
	           if b.article.visible:
	           	farenin_x = fx.value
	           	farenin_y = fy.value
	           	fixed = getattr(b.article, "fixed", False)
	           	if (not fixed) and aktif_camera is not None:
	           		farenin_x += aktif_camera.camera_x - aktif_camera.shake_x
	           		farenin_y += aktif_camera.camera_y - aktif_camera.shake_y

	           	icinde = False
	           	if b.article.tip in["rect","image","animation"]:
	           		icinde = (b.article.x <= farenin_x <= b.article.x + b.article.w) and \
	           		(b.article.y <= farenin_y <= b.article.y + b.article.h)
	           	elif b.article.tip == "circle":
	           		icinde = ((farenin_x - b.article.x) ** 2 + (farenin_y- b.article.y) ** 2) ** 0.5 <= b.article.r
	           	elif b.article.tip == "oval":
	           		icinde = ((farenin_x - b.article.x) / b.article.w) ** 2 + ((farenin_y - b.article.y) / b.article.h) ** 2 <= 1
	           	elif b.article.tip == "text":
	           	    icinde = (b.article.x <= farenin_x <= b.article.x + b.article._w) and \
             (b.article.y <= farenin_y <= b.article.y + b.article._h)
	           	else:
	           		icinde = False 
	           	if "ANDROID_ARGUMENT" in os.environ and not (maske & sdl2.SDL_BUTTON_LMASK):
	           		icinde = False
	           	if icinde and not b.button_uzerindemi:
	           	       if b.mouseoverbutton:
	           	       	b.mouseoverbutton()
	           	elif not icinde and b.button_uzerindemi:
	           	       if b.mouseleave:
	           	       	b.mouseleave()
	           	b.button_uzerindemi = icinde
	           	
	       if callback:
	       	callback()
	       
	       sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *background_color) 
	       renderer.clear()
	       
	       for ilknesne in resim_kutusu:
	       	if ilknesne.visible:
	       		renderer.copy(ilknesne.surface, dstrect=(0, 0, open_screen.width, open_screen.height))
	       rect_grup = {}
	       ekle = rect_grup.setdefault
	       cizim_listesi.sort(key=operator.attrgetter('z'))
	       
	       kam_x = 0
	       kam_y = 0
	       if aktif_camera is not None:
	       	kam_x = aktif_camera.camera_x - aktif_camera.shake_x
	       	kam_y = aktif_camera.camera_y - aktif_camera.shake_y

	       
	       for nesne1 in cizim_listesi:
	       	if nesne1.visible:
	       		if rect_grup and (nesne1.tip != "rect" or nesne1.color not in rect_grup):
	       		  for renk, liste in rect_grup.items():
	       		  	sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *renk)
	       		  	sdl2.SDL_RenderFillRects(renderer.sdlrenderer, (sdl2.SDL_Rect * len(liste))(*liste), len(liste))
	       		  rect_grup.clear()
	       		ekran_x = int(nesne1.x - kam_x)
	       		ekran_y = int(nesne1.y - kam_y)    		
	       		if nesne1.tip == "rect":
	       			r = nesne1._sdl_rect
	       			r.x = ekran_x
	       			r.y = ekran_y
	       			r.w = int(nesne1.w)      
	       			r.h = int(nesne1.h)   
	       			ekle(nesne1.color, []).append(r) 
	       		elif nesne1.tip == "circle":
	       			r = int(nesne1.r)
	       			tex = _daire_ciz(renderer, r, nesne1.color)
	       			_RECT.x = ekran_x - r
	       			_RECT.y = ekran_y - r
	       			_RECT.w = _RECT.h = 2*r + 1
	       			sdl2.SDL_RenderCopy(renderer.sdlrenderer, tex, None, _RECT)
	       		elif nesne1.tip == "oval":
	       			_oval_ciz(renderer,ekran_x,ekran_y,int(nesne1.w),int(nesne1.h),nesne1.color)
	       		elif nesne1.tip == "line":
	       			if aktif_camera is not None:
	       				ekran_x = int(nesne1.x - aktif_camera.camera_x + aktif_camera.shake_x)
	       				ekran_y = int(nesne1.y - aktif_camera.camera_y + aktif_camera.shake_y)
	       				ekran_x2 = int(nesne1.x2 - aktif_camera.camera_x + aktif_camera.shake_x)
	       				ekran_y2 = int(nesne1.y2 - aktif_camera.camera_y + aktif_camera.shake_y)
	       			else:
	       				ekran_x = int(nesne1.x)
	       				ekran_y = int(nesne1.y)
	       				ekran_x2 = int(nesne1.x2)
	       				ekran_y2 = int(nesne1.y2)
	       			_line_ciz(renderer, ekran_x, ekran_y, ekran_x2, ekran_y2, int(nesne1.w), nesne1.color)

	       		elif nesne1.tip == "polygon":
	       			anahtar = (tuple(map(tuple, nesne1.point)), nesne1.color)
	       			if getattr(nesne1, "_anahtar", None) != anahtar:
	       				if getattr(nesne1, "_tex", None):
	       					sdl2.SDL_DestroyTexture(nesne1._tex)
	       				(nesne1._tex, nesne1._ox, nesne1._oy,
	       				 nesne1._tw, nesne1._th) = _polygon_dokusu(renderer, nesne1.point, nesne1.color)
	       				nesne1._anahtar = anahtar
	       			_RECT.x = ekran_x + nesne1._ox
	       			_RECT.y = ekran_y + nesne1._oy
	       			_RECT.w = nesne1._tw
	       			_RECT.h = nesne1._th
	       			sdl2.SDL_RenderCopy(renderer.sdlrenderer, nesne1._tex, None, _RECT)
	       	
	       	if nesne1._moves_aktif:
	       		dx = nesne1._moves_x * nesne1._moves_speed * dt
	       		dy = nesne1._moves_y * nesne1._moves_speed * dt
	       		nesne1.x += dx
	       		nesne1.y += dy
	       		if nesne1.tip == "line":
	       			nesne1.x2 += dx
	       			nesne1.y2 += dy
	       		
	       	if nesne1._movesby_aktif:
	       		fark_x = nesne1._movesby_hedef_x - nesne1.x
	       		fark_y = nesne1._movesby_hedef_y - nesne1.y
	       		mesafe = (fark_x ** 2 + fark_y ** 2) ** 0.5
	       		adim = nesne1._movesby_speed * dt
	       		if mesafe <= adim:
	       			    adim_x = nesne1._movesby_hedef_x - nesne1.x
	       			    adim_y = nesne1._movesby_hedef_y - nesne1.y
	       			    nesne1.x = nesne1._movesby_hedef_x
	       			    nesne1.y = nesne1._movesby_hedef_y
	       			    nesne1._movesby_aktif = False
	       		else:
	       			    adim_x = (fark_x / mesafe) * adim
	       			    adim_y = (fark_y / mesafe) * adim
	       			    nesne1.x += adim_x
	       			    nesne1.y += adim_y
	       		if nesne1.tip == "line":
	       			     nesne1.x2 += adim_x
	       			     nesne1.y2 += adim_y
	       for renk, liste in rect_grup.items():
	       	n = len(liste)
	       	arr = (sdl2.SDL_Rect * n)()
	       	arr[:] = liste
	       	sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *renk)
	       	sdl2.SDL_RenderFillRects(renderer.sdlrenderer, arr, n)
	       		
	       
	       
	       
	       kutular.sort(key=operator.attrgetter('z'))

	       for nesne in kutular:
	       	if getattr(nesne, "_moves_aktif", False):
	       		nesne.x += nesne._moves_x * nesne._moves_speed * dt
	       		nesne.y += nesne._moves_y * nesne._moves_speed * dt
	       	if getattr(nesne, "_movesby_aktif", False):
	       		fark_x = nesne._movesby_hedef_x - nesne.x
	       		fark_y = nesne._movesby_hedef_y - nesne.y
	       		mesafe = (fark_x ** 2 + fark_y ** 2) ** 0.5
	       		adim = nesne._movesby_speed * dt
	       		if mesafe <= adim:
	       		  nesne.x = nesne._movesby_hedef_x
	       		  nesne.y = nesne._movesby_hedef_y
	       		  nesne._movesby_aktif = False
	       		else:
	       		  nesne.x += fark_x / mesafe * adim
	       		  nesne.y += fark_y / mesafe * adim
	       	if not nesne.visible:
	       		continue
	       	ekran_x = int(nesne.x)
	       	ekran_y = int(nesne.y)
	       	if aktif_camera is not None:
	       		ekran_x = int(nesne.x - aktif_camera.camera_x)
	       		ekran_y = int(nesne.y - aktif_camera.camera_y)
	       		ekran_x += aktif_camera.shake_x
	       		ekran_y += aktif_camera.shake_y     		
	       	if nesne.tip == "image":
	       		if nesne.fixed == False:
	       			renderer.copy(nesne.surface, dstrect=(ekran_x, ekran_y, int(nesne.w), int(nesne.h)))
	       		else:
	       			renderer.copy(nesne.surface, dstrect=(int(nesne.x), int(nesne.y), int(nesne.w), int(nesne.h)))
	       			

	       	elif nesne.tip == "animation":
	       		current_time = sdl2.SDL_GetTicks()
	       		if current_time - nesne.last >= nesne.frame_delay:
	       			nesne.current_frame = (nesne.current_frame + 1) % len(nesne.animation)
	       			nesne.last += nesne.frame_delay
	       			if current_time - nesne.last > nesne.frame_delay:
	       				nesne.last = current_time
	       			
	       		aktif_resim = nesne.animation[nesne.current_frame]
	       		if nesne.fixed == False:
	       			renderer.copy(aktif_resim, dstrect=(ekran_x, ekran_y, int(nesne.w), int(nesne.h)))
	       		else:
	       			renderer.copy(aktif_resim, dstrect=(int(nesne.x),int(nesne.y), int(nesne.w), int(nesne.h)))

	       	else:
	       		_yazi_ciz(renderer, nesne, ekran_x, ekran_y)

	       	

	       
	       for nesne5 in list(stop_kutusu):
	       	if nesne5 not in stop_kutusu:
	               continue 
	       	if not nesne5.fonksiyon_calisti and sdl2.SDL_GetTicks() >= nesne5.sure:
	       		stop_kutusu.remove(nesne5)
	       		nesne5.function()           
	       		nesne5.fonksiyon_calisti = True 
	       
	       entry_kutusu.sort(key=lambda nesne: nesne.z)
	       for nesne7 in entry_kutusu:
	           if nesne7.visible:
	               maxMetin = int(nesne7.w // (nesne7.font_size * 0.5))
	               gorunen_yazi = nesne7.text[-maxMetin:]
	               ekran_x = int(nesne7.x)
	               ekran_y = int(nesne7.y)
	               if aktif_camera is not None:
	                   ekran_x = int(nesne7.x - aktif_camera.camera_x) + aktif_camera.shake_x
	                   ekran_y = int(nesne7.y - aktif_camera.camera_y) + aktif_camera.shake_y

	               if nesne7.fixed:
	                   entry_rect = sdl2.SDL_Rect(int(nesne7.x), int(nesne7.y), int(nesne7.w), int(nesne7.h))
	               else:
	                   entry_rect = sdl2.SDL_Rect(int(ekran_x), int(ekran_y), int(nesne7.w), int(nesne7.h))
	               sdl2.SDL_SetRenderDrawColor(renderer.sdlrenderer, *nesne7.color1)
	               sdl2.SDL_RenderFillRect(renderer.sdlrenderer, ctypes.byref(entry_rect))

	               if nesne7.text != "":
	                   if nesne7._son != gorunen_yazi:
	                       if nesne7._tex:
	                           sdl2.SDL_DestroyTexture(nesne7._tex)
	                       font_key = (nesne7.font, nesne7.font_size)
	                       if font_key not in _font_cache:
	                           _font_cache[font_key] = ttf.TTF_OpenFont(nesne7.font.encode(), nesne7.font_size)
	                       if not _font_cache[font_key]:
	                           raise ValueError("Cobrapad Error: Font could not be loaded.")
	                       font = _font_cache[font_key]
	                       text_bytes = gorunen_yazi.encode('utf-8')
	                       renk_sdl = sdl2.SDL_Color(*nesne7.color2)
	                       surface = ttf.TTF_RenderUTF8_Blended(font, text_bytes, renk_sdl)
	                       if not surface:
	                           continue
	                       nesne7._tex = sdl2.SDL_CreateTextureFromSurface(renderer.sdlrenderer, surface)
	                       nesne7._tw = surface.contents.w
	                       nesne7._th = surface.contents.h
	                       sdl2.SDL_FreeSurface(surface)
	                       nesne7._son = gorunen_yazi

	                   if nesne7._tex:
	                       if nesne7.fixed:
	                           text_rect = sdl2.SDL_Rect(int(nesne7.x) + 10, int(nesne7.y) + 12, nesne7._tw, nesne7._th)
	                       else:
	                           text_rect = sdl2.SDL_Rect(int(ekran_x) + 10, int(ekran_y) + 12, nesne7._tw, nesne7._th)
	                       sdl2.SDL_RenderCopy(renderer.sdlrenderer, nesne7._tex, None, ctypes.byref(text_rect))
	               
	               elif nesne7.text == "" and nesne7.placeholder != "" and not nesne7.active:
	               	if nesne7._ph_tex is None:
	               		font_key2 = (nesne7.font, nesne7.font_size)
	               		if font_key2 not in _font_cache:
	               			_font_cache[font_key2] = ttf.TTF_OpenFont(nesne7.font.encode(), nesne7.font_size)
	               		if not _font_cache[font_key2]:
	               			raise ValueError("Cobrapad Error: Font could not be loaded.")
	               		renk_sdl2 = sdl2.SDL_Color(*nesne7.color2[:3], 80)
	               		surface2 = ttf.TTF_RenderUTF8_Blended(_font_cache[font_key2], nesne7.placeholder.encode('utf-8'), renk_sdl2)
	               		if not surface2:
	               			continue
	               		nesne7._ph_tex = sdl2.SDL_CreateTextureFromSurface(renderer.sdlrenderer, surface2)
	               		nesne7._ph_w = surface2.contents.w
	               		nesne7._ph_h = surface2.contents.h
	               		sdl2.SDL_FreeSurface(surface2)
	               	if nesne7.fixed:
	               		text_rect2 = sdl2.SDL_Rect(int(nesne7.x) + 10, int(nesne7.y) + 12, nesne7._ph_w, nesne7._ph_h)
	               	else:
	               		text_rect2 = sdl2.SDL_Rect(int(ekran_x) + 10, int(ekran_y) + 12, nesne7._ph_w, nesne7._ph_h)
	               	sdl2.SDL_RenderCopy(renderer.sdlrenderer, nesne7._ph_tex, None, ctypes.byref(text_rect2))
	                   
	                   
	       		
			
         





	      
	       		  	
	       		  	
	       
	       		  		 
	           		 



	       
	       		
	       	
	       	
	       	
	       
	       	
	       
	       		
	       
	       renderer.present()
	       gecen = sdl2.SDL_GetTicks() - start
	       if gecen < _kare_suresi:
	                   sdl2.SDL_Delay(int(_kare_suresi - gecen))
	        
     
screen = ScreenManager()
draw = DrawManager()
add = AddManager()
display = DisplayManager()
keys = KeysManager()













