import pygame
from pygame._sdl2 import video
import textwrap

class Button:
    def __init__(self, x, y, width, height, text, text_color, gamedata, номеризображения, text_size, text_key = 'menu'): 
        self.text_size = text_size
        self.gamedata = gamedata
        self.x = x 
        self.y = y

        self.ch_color = None
        
        self.text_key = text_key
        self.width = width
        self.height = height
        self.text_color = text_color
        self.text = text
        self.text = textwrap.fill(self.text, width=10)
        self.номеризображения = номеризображения
        self.image = None
        self.rect = None

        # Кеширование
        self.old_text = None
        self.text_surface_cache = None
        self.old_номеризображения = None
        self.image_texture = None
        self.text_texture = None
        self.surface_cache = None

        self.font = pygame.font.Font(self.gamedata.font_name, self.gamedata.get_font_size(self.text_size))
        self.update_text_surface()
        self.name = None

    def update_text_surface(self):

        if self.old_text != self.text and self.text:
            
            self.text_surface_cache = self.font.render(self.text, True, self.text_color)
            self.old_text = self.text



            self.text_texture = video.Texture.from_surface(self.gamedata.renderer, self.text_surface_cache)

            self.text_rect = self.text_surface_cache.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        if not self.text:
            self.text_texture = None

    def update_image(self):
        if self.old_номеризображения != self.номеризображения:
            # Без всяких проверок - если изображение кривое, пусть вылетает!
           try:
                self.surface_cache = pygame.transform.scale(
                    self.gamedata.изображения['additional'][self.номеризображения], 
                    (self.width, self.height)
                )
           except: 
                            raise ValueError ('Надо добавить новый словарь изображений')

           self.old_номеризображения = self.номеризображения
            
            # Сразу создаем текстуру для изображения
           self.image_texture = video.Texture.from_surface(
                self.gamedata.renderer, 
                self.surface_cache
            )

    def draw(self, screen = None):
        self.update_text_surface()


        self.update_image()


        if self.ch_color:
               self.image_texture.color = self.ch_color

        self.image_texture.draw (dstrect= (self.x, self.y, self.width, self.height))

        if self.ch_color:
               self.image_texture.color = ((255,255,255,255))
        if self.text_texture:
           
           

           self.text_texture.draw (dstrect= (self.text_rect),)

           

    def is_clicked(self, mouse_pos, use_sound = True):
        if self.x <= mouse_pos[0] <= self.x + self.width and self.y <= mouse_pos[1] <= self.y + self.height:
            return True
        return False

    def is_under_cursor(self, mouse_pos):
        return self.x < mouse_pos[0] < self.x + self.width and self.y < mouse_pos[1] < self.y + self.height

    def update_text(self, new_text):
        self.text = new_text
        self.text = textwrap.fill(self.text, width=10)

    def update_coords(self):
        self.text_rect = self.text_surface_cache.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
class Button2(Button):
    def __init__(self, x, y, width, height, text, text_color, gamedata, номеризображения, text_size, text_key='menu', texture=None): 
        self.text_size = text_size
        self.gamedata = gamedata
        
        self.text_key = text_key
        self.width = width
        self.height = height
        
        # Центрирование координат (как в TextInput)
        self.x = x - width // 2  
        self.y = y - height // 2
        
        self.text_color = text_color
        self.text = text
        self.text = textwrap.fill(self.text, width=10)
        
        self.номеризображения = номеризображения
        self.image = None
        self.rect = None
        self.image_texture = None
        self.text_texture = None
        
        # --- НОВОЕ: Хранение переданной текстуры ---
        self.custom_texture = texture 
        # ------------------------------------------

        self.font = pygame.font.Font(self.gamedata.font_name, self.gamedata.get_font_size(self.text_size))
        self.text_surface = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surface.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        self.name = None
        
        # Кеширование
        self.old_text = None
        self.text_surface_cache = None
        self.old_номеризображения = None
        self.surface_cache = None


class DialogWindow:
    def __init__(self, gamedata, player):
        self.gamedata = gamedata
        self.player = player
        self.renderer = self.gamedata.renderer
        self.gpu_font = self.gamedata.gpu_font
        
        # Параметры окна
        self.width = self.gamedata.screen_x * 0.65
        self.height = self.gamedata.screen_y * 0.382

        self.x = self.gamedata.screen_x * 0.3
        self.y = self.gamedata.screen_y * 0.0455
        
        # Текстура-холст окна
        self.canvas = video.Texture(self.renderer, (self.width, self.height), target=True)
        self.canvas.blend_mode = 1 

        self.full_text = ""
        self.current_index = 0
        
        # Базовые отступы
        self.pad_x = int(self.gamedata.screen_x * 0.01)
        self.pad_y = int(self.gamedata.screen_y * 0.01) # Удобнее привязать к Y

        # Запоминаем стартовый X для текста (будет меняться, если есть портрет)
        self.text_start_x = self.pad_x
        self.cursor_x = self.text_start_x
        self.cursor_y = self.pad_y

        self.is_animating = False
        self.speed = 1.5 
        self.accumulator = 0.0

        # Очищаем холст при инициализации
        prev_target = self.renderer.target
        self.renderer.target = self.canvas
        self.renderer.draw_color = (35, 35, 35, 255) 
        self.renderer.clear()
        self.renderer.target = prev_target
    def start_message(self, text, advisor_key=None):
        """Очистка холста, отрисовка затемненной подложки, советника и текста"""
        
        prev_target = self.renderer.target
        self.renderer.target = self.canvas
        
        # 1. Фоновая очистка всего окна (базовый цвет)
        self.renderer.draw_color = (35, 35, 35, 255) 
        self.renderer.clear()

        # Сбрасываем стартовый X по умолчанию
        self.text_start_x = self.pad_x

        # 2. Логика советника
        advisers_dict = self.gamedata.текстуры.get('advisers', {})
        
        if advisor_key and advisor_key in advisers_dict:
            # --- ОТРИСОВКА ТЕМНОЙ ПОДЛОЖКИ ---
            # Ширина подложки: отступ + размер аватара + отступ
            adv_size = int(self.gamedata.screen_x * 0.14)
            bg_width = adv_size + self.pad_x * 2
            
            # Рисуем прямоугольник чуть темнее основного фона (например, 25, 25, 25)
            self.renderer.draw_color = (25, 25, 25, 255)
            # Прямоугольник на всю высоту холста в левой части
            self.renderer.fill_rect((0, 0, bg_width, self.height))
            # ---------------------------------

            advisor_tex = advisers_dict[advisor_key]
            
            # Центрируем портрет
            adv_x = self.pad_x
            adv_y = int((self.height - adv_size) / 2) - self.gamedata.screen_y * 0.025 
            
            advisor_tex.draw(dstrect=(adv_x, adv_y, adv_size, adv_size))
            
            # Отрисовка имени
            name_key = f'adv_{advisor_key}'
            advisor_name = self.gamedata.chosen_language.get(name_key, advisor_key)
            name_tex = self.gamedata.gpu_font2.get_text(advisor_name, color=(147, 147, 147))
            
            if name_tex:
                name_x = adv_x + (adv_size - name_tex.width) // 2
                name_y = adv_y + adv_size + self.gamedata.screen_y * 0.015
                name_tex.draw(dstrect=(name_x, name_y, name_tex.width, name_tex.height))

            # Сдвиг для основного текста теперь четко за границей подложки
            self.text_start_x = bg_width + self.pad_x *2

        self.renderer.target = prev_target

        # 3. Подготовка текста
        wrap_chars = 55 if advisor_key else 85
        self.full_text = textwrap.fill(text, wrap_chars)

        # 4. Сброс каретки и таймеров   
        self.current_index = 0
        self.cursor_x = self.text_start_x
        self.cursor_y = self.pad_y
        self.accumulator = 0.0
        self.is_animating = True

    def update(self):
        if not self.is_animating:
            return
        
        dt = self.gamedata.dtmt
        self.accumulator += self.speed * dt
        chars_to_add = int(self.accumulator)
        self.accumulator -= chars_to_add

        if chars_to_add > 0:
            prev_target = self.renderer.target
            self.renderer.target = self.canvas
            
            self.gpu_font.atlas_texture.blend_mode = 1

            for _ in range(chars_to_add):
                if self.current_index >= len(self.full_text):
                    self.is_animating = False
                    break
                
                char = self.full_text[self.current_index]
                
                # Логика переноса строки
                if char == '\n':
                    # ВАЖНО: возвращаем каретку не на жесткий X, а на text_start_x
                    self.cursor_x = self.text_start_x 
                    self.cursor_y += int(self.gpu_font.max_char_h * 1.2)
                elif char == ' ':
                    self.cursor_x += self.gpu_font.max_char_h // 3
                else:
                    char_data = self.gpu_font.char_map.get(char)
                    if char_data:
                        src_x, src_y, w, h = char_data
                        
                        self.gpu_font.atlas_texture.draw(
                            srcrect=(src_x, src_y, w, h),
                            dstrect=(self.cursor_x, self.cursor_y, w, h)
                        )
                        self.cursor_x += w + 1 # Kerning
                
                self.current_index += 1

            self.renderer.target = prev_target

    def draw(self):
        self.canvas.draw(dstrect=(self.x, self.y, self.width, self.height))


class ChoiceWindow (DialogWindow):
    def __init__(self, gamedata, player, choices_list =[], choices_name = None, effect = None, adv_name = None, is_info=False, title_text_key=None):
        self.gamedata = gamedata
        self.player = player
        self.renderer = self.gamedata.renderer
        self.gpu_font = self.gamedata.gpu_font
        self.effect = effect

        self.title_text_key = title_text_key

        if self.title_text_key is not None:
            title_str = self.gamedata.chosen_language[self.title_text_key]
            title_surf = self.gamedata.font3.render(title_str, True, (255, 220, 150))
            self.title_texture = video.Texture.from_surface(self.renderer, title_surf)

            self.title_x = (self.gamedata.screen_x - self.title_texture.width) // 2
            self.title_y = int(self.gamedata.screen_y * 0.25)
        
        # Параметры окна
        self.width = self.gamedata.screen_x * 0.65
        self.height = self.gamedata.screen_y * 0.382

        self.x = int ((self.gamedata.screen_x - self.width) //2)
        self.y = int (self.gamedata.screen_y * 0.3)

        self.pad_x = int(self.gamedata.screen_x * 0.01)
        self.pad_y = int(self.gamedata.screen_y * 0.01) # Удобнее привязать к Y

        # Запоминаем стартовый X для текста (будет меняться, если есть портрет)
        self.text_start_x = self.pad_x
        self.cursor_x = self.text_start_x
        self.cursor_y = self.pad_y

        self.is_info = is_info # Сохраняем флаг
        
        # Если это просто инфо-окно и список пуст, подставляем кнопку "Да!"
        if self.is_info and not choices_list:
            choices_list = ['кнопка_да']

        
        # Текстура, в которую будем "дорисовывать" буквы
        self.canvas = video.Texture(self.renderer, (self.width, self.height), target=True)
        self.canvas.blend_mode = 1 
        
        self.full_text = ""
        self.current_index = 0
        self.buttons = []
        self.cursor_x = int (self.gamedata.screen_x * 0.01)
        self.cursor_y = int (self.gamedata.screen_x * 0.01)
        self.is_animating = False
        
        self.speed = 1.5 # Символов в секунду
        self.accumulator = 0.0


        self.start_message (self.gamedata.chosen_language[choices_name], adv_name)
        self.create_buttons (choices_list=choices_list)




    def draw_button_glow(self, button):
        glow_tex = self.gamedata.текстуры['additional']['square_glow']
        
        # 2 — это SDL_BLENDMODE_ADD. Оно заставит свечение "гореть"
        glow_tex.blend_mode = 1 
        
        # Цвет можно оставить белым или сделать чуть теплее
        glow_tex.color = (255, 255, 255)
        glow_tex.alpha = 180 # Настраивай прозрачность под свой вкус
        
        # Расчет размеров (центровка)
        glow_margin = int(button.width * 0.2) # Сделаем чуть побольше для кнопок
        glow_w = button.width + glow_margin
        glow_h = button.height + glow_margin
        
        glow_x = button.x - (glow_w - button.width) // 2
        glow_y = button.y - (glow_h - button.height) // 2
        
        # Рисуем
        glow_tex.draw(dstrect=(int(glow_x), int(glow_y), int(glow_w), int(glow_h)))
    def create_buttons (self, choices_list):
        self.buttons = []
        
        width = int (self.gamedata.screen_x * 0.1)
        height = int (self.gamedata.screen_x * 0.1)
        width_padding = int (self.gamedata.screen_x * 0.05)
        b_full_width = len (choices_list) * width + (width_padding * (len (choices_list) - 1))

        start_x = ((self.gamedata.screen_x - b_full_width) //2) + width //2
        start_y = self.gamedata.screen_y * 0.8

        for choice in  choices_list:
            button = Button2 (x = start_x, y = start_y, width = width, height = height, text = self.gamedata.chosen_language [choice], gamedata = self.gamedata, номеризображения='button2',
                              text_size = 22, text_key = choice, text_color = (255,255,255))
            button.name = choice
            start_x += width + width_padding
            self.buttons.append (button)
        


    
    def handle_events (self,event):
         if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  
                for button in self.buttons:
                    if button.is_clicked (event.pos):
                        if not self.is_info:
                            self.effect.trigger_choice(button.name)
                        self.gamedata.game.stop_choice_mode ()


    def update(self, mousepos):
        if not self.is_animating:
            return
        
        
        
        
        dt = self.gamedata.dtmt
        self.accumulator += self.speed * dt
        chars_to_add = int(self.accumulator)
        self.accumulator -= chars_to_add

        if chars_to_add > 0:
            prev_target = self.renderer.target
            self.renderer.target = self.canvas
            
            self.gpu_font.atlas_texture.blend_mode = 1

            for _ in range(chars_to_add):
                if self.current_index >= len(self.full_text):
                    self.is_animating = False
                    break
                
                char = self.full_text[self.current_index]
                
                # Логика переноса строки
                if char == '\n':
                    # ВАЖНО: возвращаем каретку не на жесткий X, а на text_start_x
                    self.cursor_x = self.text_start_x 
                    self.cursor_y += int(self.gpu_font.max_char_h * 1.2)
                elif char == ' ':
                    self.cursor_x += self.gpu_font.max_char_h // 3
                else:
                    char_data = self.gpu_font.char_map.get(char)
                    if char_data:
                        src_x, src_y, w, h = char_data
                        
                        self.gpu_font.atlas_texture.draw(
                            srcrect=(src_x, src_y, w, h),
                            dstrect=(self.cursor_x, self.cursor_y, w, h)
                        )
                        self.cursor_x += w + 1 # Kerning
                
                self.current_index += 1

            self.renderer.target = prev_target

    def draw(self, mousepos):

        if self.title_text_key is not None:
            self.title_texture.draw(dstrect=(self.title_x, self.title_y,self.title_texture.width, self.title_texture.height))
        for button in self.buttons:
            if button.is_under_cursor(mousepos):
                self.draw_button_glow(button)
                button.ch_color = (255, 255, 255, 255)  
            else:
                button.ch_color = (200, 200, 200, 255)  
        self.canvas.draw(dstrect=(self.x, self.y, self.width, self.height))

        for button in self.buttons:
            button.draw ()
        
    