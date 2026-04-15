import pygame

from pygame._sdl2 import video
import textwrap
import random
import math
from collections import deque
class VisualCard:
    def __init__(self, gamedata, card_data, x, y, width, height, alpha=255, card = None):
        self.gamedata = gamedata
        self.card_data = card_data
        self.card = card
        
        # Позиция и размер
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.alpha = alpha
        
        # Кешированные текстуры
        self.name_texture = None
        self.damage_texture = None
        self.cost_texture = None
        self.desc_texture = None
        self.tags_texture = None  # <-- Добавлено: одна текстура для всех тегов с фоном
        
        self._create_all_textures()

    def _create_all_textures(self):
        max_text_width = int(self.width * 1.6) 

        # 1. Название
        name_key = f"{self.card_data.name}_name"
        display_name = self.gamedata.chosen_language.get(name_key, self.card_data.name)
        display_name = textwrap.fill(display_name, 12)
        name_surf = self.gamedata.font4.render(display_name, True, (255, 255, 255))
        self.name_texture = video.Texture.from_surface(self.gamedata.renderer, name_surf)
        
        # 2. Урон
        if hasattr(self.card_data, "damage"):
            damage_text = str(self.card_data.damage) + "атк"
            damage_surf = self.gamedata.font4.render(damage_text, True, (255, 255, 255))
            self.damage_texture = video.Texture.from_surface(self.gamedata.renderer, damage_surf)
        
        # 3. Стоимость
        if hasattr(self.card_data, "cost"):
            cost_text = str(self.card_data.cost)
            cost_surf = self.gamedata.font6.render(cost_text, True, (171, 171, 171))
            self.cost_texture = video.Texture.from_surface(self.gamedata.renderer, cost_surf)
        
        # 4. Описание
        if self.card and self.card.event_title_key:
            desc_text = self.gamedata.chosen_language['событие'] + ': ' + self.gamedata.chosen_language[self.card.event_title_key]
        else:
            desc_text = self.gamedata.chosen_language.get(self.card_data.name, "Нет описания")
        wrapped_lines = self._wrap_text(desc_text, self.gamedata.font4, max_text_width)
        
        line_height = self.gamedata.font4.size("Tg")[1]
        total_height = line_height * len(wrapped_lines)
        
        bg_padding = 6
        
        desc_surface = pygame.Surface((max_text_width + bg_padding * 2, total_height + bg_padding * 2), pygame.SRCALPHA)
        desc_surface.fill((20, 20, 20, 205))
        
        y_offset = bg_padding
        for line in wrapped_lines:
            line_surf = self.gamedata.font4.render(line, True, (255, 255, 255))
            desc_surface.blit(line_surf, (bg_padding, y_offset))
            y_offset += line_height
        
        self.desc_texture = video.Texture.from_surface(self.gamedata.renderer, desc_surface)
        
        # 5. Теги (Создание единой текстуры с подложкой)
        if hasattr(self.card_data, "tags") and self.card_data.tags:
            tag_gap = 10
            row_gap = 5
            bg_padding_tags = 6
            max_row_width = int(self.width * 1.1)
            
            # Сначала симулируем раскладку, чтобы узнать итоговый размер
            current_x = 0
            current_y = 0
            max_w_in_row = 0
            current_row_h = 0
            
            # Временный список для хранения размеров тегов, чтобы не рендерить дважды
            temp_tag_sizes = []
            
            for tag in self.card_data.tags:
                tag_text = self.gamedata.chosen_language[f't_{tag}']
                tag_text = f'[{tag_text}]'
                # Получаем размер текста
                t_w, t_h = self.gamedata.font4.size(tag_text)
                temp_tag_sizes.append((tag_text, t_w, t_h))
                
                # Логика переноса строки (такая же, как в draw раньше)
                if current_x + t_w > max_row_width and current_x > 0:
                    current_y += current_row_h + row_gap
                    current_x = 0
                    current_row_h = 0
                
                # Обновляем максимумы
                if current_x + t_w > max_w_in_row:
                    max_w_in_row = current_x + t_w
                    
                if t_h > current_row_h:
                    current_row_h = t_h
                
                # Сдвигаем курсор
                current_x += t_w + tag_gap

            # Итоговые размеры поверхности для тегов
            if temp_tag_sizes:
                final_width = max_w_in_row + bg_padding_tags * 2
                final_height = current_y + current_row_h + bg_padding_tags * 2
                
                # Создаем поверхность
                tags_surface = pygame.Surface((final_width, final_height), pygame.SRCALPHA)
                # Рисуем подложку (темно-серый, полупрозрачный)
                tags_surface.fill((20, 20, 20, 205)) 
                
                # Рисуем теги на поверхности
                draw_x = bg_padding_tags
                draw_y = bg_padding_tags
                row_h_tracker = 0
                
                for tag_text, t_w, t_h in temp_tag_sizes:
                    # Проверка переноса при отрисовке
                    if draw_x + t_w - bg_padding_tags > max_row_width and draw_x > bg_padding_tags:
                         draw_y += row_h_tracker + row_gap
                         draw_x = bg_padding_tags
                         row_h_tracker = 0
                         
                    tag_surf = self.gamedata.font4.render(tag_text, True, (200, 200, 100))
                    tags_surface.blit(tag_surf, (int(draw_x), int(draw_y)))
                    
                    draw_x += t_w + tag_gap
                    if t_h > row_h_tracker:
                        row_h_tracker = t_h

                # Конвертируем в текстуру
                self.tags_texture = video.Texture.from_surface(self.gamedata.renderer, tags_surface)
                    # 6. Панель-подложка вокруг всего
            panel_padding = 10
            
            # Считаем полную ширину
            panel_w = self.width + panel_padding * 2
            # desc и tags чуть шире из-за padding -6, учитываем
            if self.desc_texture and self.desc_texture.width > self.width:
                panel_w = self.desc_texture.width + 12 + panel_padding * 2
            if self.tags_texture and self.tags_texture.width + 12 > panel_w - panel_padding * 2:
                panel_w = self.tags_texture.width + 12 + panel_padding * 2
            panel_w  = int (panel_w* 1.2)

            # Считаем полную высоту
            panel_h = self.height + panel_padding * 2
            if self.desc_texture:
                panel_h += 15 + self.desc_texture.height + 10  # gap + desc + gap
            if self.tags_texture:
                panel_h += self.tags_texture.height + 5

            self.panel_surface = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
            self.panel_surface.fill((20, 20, 20, 130))
            pygame.draw.rect(self.panel_surface, (60, 60, 60, 170), 
                            self.panel_surface.get_rect(), width=2, border_radius=8)
            self.panel_texture = video.Texture.from_surface(self.gamedata.renderer, self.panel_surface)
            
            # Смещение панели относительно карты
            self.panel_offset_x = -(panel_w - self.width) // 2
            self.panel_offset_y = -panel_padding

    def _wrap_text(self, text, font, max_width):
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if font.size(test_line)[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
                    current_line = []
        if current_line:
            lines.append(' '.join(current_line))
        return lines

    def draw(self):
        """Отрисовка карты и всех элементов с текущей альфой"""
        
        current_alpha = int(self.alpha)
        current_alpha = max(0, min(255, current_alpha))

        if self.panel_texture:
            self.panel_texture.alpha = current_alpha
            self.panel_texture.draw(dstrect=(
                int(self.x + self.panel_offset_x),
                int(self.y + self.panel_offset_y),
                self.panel_texture.width,
                self.panel_texture.height
            ))
        
        # 1. Основная текстура карты
        main_tex = self.gamedata.текстуры["cards"][self.card_data.name]
        main_tex.alpha = current_alpha
        main_tex.draw(dstrect=(self.x, self.y, self.width, self.height))
        
        padding = 10
        
        # 2. Стоимость (лево верх)
        if self.cost_texture:
            self.cost_texture.alpha = current_alpha
            self.cost_texture.draw(dstrect=(
                int(self.x + padding), int(self.y + padding),
                self.cost_texture.width, self.cost_texture.height
            ))
            
        # 3. Урон (право верх)
        if self.damage_texture:
            self.damage_texture.alpha = current_alpha
            self.damage_texture.draw(dstrect=(
                int(self.x + self.width - self.damage_texture.width - padding),
                int(self.y + padding),
                self.damage_texture.width, self.damage_texture.height
            ))
            
        # 4. Название (центр низ карты)
        if self.name_texture:
            self.name_texture.alpha = current_alpha
            name_x = self.x + (self.width - self.name_texture.width) // 2
            name_y = self.y + self.height - self.name_texture.height - 5
            self.name_texture.draw(dstrect=(
                int(name_x), int(name_y),
                self.name_texture.width, self.name_texture.height
            ))
            
        # 5. Описание (ПОД картой, по центру)
        desc_y = self.y + self.height + 15
        if self.desc_texture:
            self.desc_texture.alpha = current_alpha
            # Центрируем по горизонтали относительно карты
            center_x = self.x + self.width // 2
            desc_x = center_x - self.desc_texture.width // 2
            
            self.desc_texture.draw(dstrect=(
                int(desc_x), 
                int(desc_y),
                self.desc_texture.width, 
                self.desc_texture.height
            ))
            desc_y += self.desc_texture.height + 10

        # 6. Теги (ПОД описанием, по центру)
        if self.tags_texture:
            self.tags_texture.alpha = current_alpha
            # Центрируем по горизонтали относительно карты
            center_x = self.x + self.width // 2
            tags_x = center_x - self.tags_texture.width // 2
            
            self.tags_texture.draw(dstrect=(
                int(tags_x), 
                int(desc_y), # Сразу после описания
                self.tags_texture.width, 
                self.tags_texture.height
            ))
        
        # Сброс альфы основной текстуры (если нужно)
        main_tex.alpha = 255
class Particle:
    def __init__(self, gamedata, texture, alpha, speed_x, speed_y, antialpha, animation, width, height, angle):
        self.gamedata = gamedata
        self.animation = animation
        self.texture = texture
        self.alpha = alpha
        self.speed_x = speed_x
        self.speed_y = speed_y
        self.antialpha = antialpha
        self.width = width
        self.height = height
        self.angle = angle
        self.dx = 0
        self.dy = 0

    def update(self):
        dtmt = self.gamedata.dtmt

        self.alpha -= self.antialpha * dtmt
        
        if self.alpha <= 0:
            self.animation.delete_particle(self)
            return

        self.dx += self.speed_x * dtmt
        self.dy += self.speed_y * dtmt

        if self.animation.need_rotating:
            self.angle += self.animation.rotation_speed * dtmt

    def draw(self, center_x, center_y):
        draw_x = center_x + self.dx
        draw_y = center_y + self.dy
        
        w = int(self.width)
        h = int(self.height)

        self.texture.alpha = int(max(0, min(255, self.alpha)))
        self.texture.draw(
            dstrect=(int(draw_x - w // 2), int(draw_y - h // 2), w, h),
            angle=self.angle
        )
        self.texture.alpha = 255
class AnimatedSprite:
    def __init__(self, gamedata, textures, frame_duration=5):
        self.gamedata = gamedata
        self.textures = textures
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.timer = 0

    def update(self):
        dtmt = self.gamedata.dtmt
        self.timer += dtmt
        if self.timer >= self.frame_duration:
            self.timer = 0
            self.current_frame = (self.current_frame + 1) % len(self.textures)

    def draw(self, x, y, width, height, angle=0):
        """Рисует текущий кадр по центру в заданном прямоугольнике"""
        tex = self.textures[self.current_frame]

        tex.draw(dstrect=(int(x - width // 2), int(y - height // 2), int(width), int(height)), angle=angle)
    def get_current_texture(self):
        return self.textures[self.current_frame]

class Animation:
    def __init__ (self,gamedata,manager,name,  ref = None,value = None, on_end_value = None):
        self.gamedata = gamedata
        self.anim_manager = manager
        self.name = name
        self.value = value
        self.ref = ref
        self.end_value = on_end_value
        self.offset_x = 0
        self.offset_y = 0
        self.alpha = 255

class OneOffAnim(Animation):
    def __init__(self, gamedata, manager, name, ref, textures, frame_duration=5, width=None, height=None, scale = 1.0):
        super().__init__(gamedata, manager, name, ref)
        
        self.textures = textures
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.timer = 0
        self.is_finished = False
        
        # Размеры
        self.width = width if width is not None else ref.width
        self.height = height if height is not None else ref.height



        self.width = int (self.width * scale)
        self.height = int (self.height * scale)


    def update(self):
        if self.is_finished:
            return

        dtmt = self.gamedata.dtmt
        self.timer += dtmt
        
        if self.timer >= self.frame_duration:
            self.timer = 0
            
            # Переходим к следующему кадру
            self.current_frame += 1
            
            # Если кадры кончились -> завершаем
            if self.current_frame >= len(self.textures):
                self.is_finished = True

    def draw(self):
        if self.is_finished:
            return
            
        # Центр референса
        cx = self.ref.x + self.ref.width // 2
        cy = self.ref.y + self.ref.height // 2
        
        # Рисуем текущий кадр по центру
        tex = self.textures[self.current_frame]
        tex.draw(
            dstrect=(
                int(cx - self.width // 2), 
                int(cy - self.height // 2), 
                self.width, 
                self.height
            )
        )

class CreatureProjectileAnim(Animation):
    def __init__(self, gamedata, manager, name, source_card, target_icon, damage, textures):
        super().__init__(gamedata, manager, name)
        
        self.source = source_card
        self.target = target_icon
        self.damage = damage
        self.textures = textures
        
        self.sprite = AnimatedSprite(gamedata, textures, frame_duration=4)
        
        # Размер зависит от урона
        self.size = 30 + damage // 5 
        
        # Старт и финиш
        self.x = source_card.x + source_card.width // 2
        self.y = source_card.y + source_card.height // 2
        self.target_x = target_icon.x + target_icon.width // 2
        self.target_y = target_icon.y + target_icon.height // 2
        
        self.speed = 30
        self.is_finished = False

    def update(self):
        self.sprite.update()
        
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx**2 + dy**2)
        
        if dist < self.speed * self.gamedata.dtmt:
            # Прилетели
            self.is_finished = True
            
            # === ГЛАВНАЯ СВЯЗЬ ===
            # Находим активный шар и кидаем в него урон
            if hasattr(self.gamedata, 'current_accumulator') and self.gamedata.current_accumulator:
                self.gamedata.current_accumulator.add_damage(self.damage)
        else:
            # Летим
            self.x += (dx / dist) * self.speed * self.gamedata.dtmt
            self.y += (dy / dist) * self.speed * self.gamedata.dtmt

    def draw(self):
        self.sprite.draw(self.x, self.y, self.size, self.size)
class ChargeBallAnim(Animation):
    def __init__(self, gamedata, manager, source_card, damage, textures):
        super().__init__(gamedata, manager, "charge_ball")
        
        self.source = source_card
        self.damage = damage
        self.textures = textures
        
        # Анимация
        self.sprite = AnimatedSprite(gamedata, textures, frame_duration=4)
        
        # Логика
        self.is_launched = False # Флаг, что выстрелил
        # УБРАЛИ timer и delay! Теперь он вечный, пока не скажут.
        
        # Текстура цифры
        self.damage_texture = None
        self._update_damage_texture()

    def _update_damage_texture(self):
        surf = self.gamedata.font.render(str(self.damage), True, (255, 255, 255))
        self.damage_texture = video.Texture.from_surface(self.gamedata.renderer, surf)

    def update(self):
        # Просто крутим анимацию, пока висим
        self.sprite.update()
        # Больше тут ничего нет! Никакого self.is_finished = True

    def draw(self):
        # Если запущен (превратился в снаряд) - не рисуем на карте
        if self.is_launched: 
            return

        cx = self.source.x + self.source.width // 2
        cy = self.source.y + self.source.height // 2
        
        size = 30 + self.damage // 5
        self.sprite.draw(cx, cy, size, size)
        
        if self.damage_texture:
             self.damage_texture.draw(
                dstrect=(int(cx - self.damage_texture.width // 2), 
                         int(cy - self.damage_texture.height // 2), 
                         self.damage_texture.width, 
                         self.damage_texture.height)
            )


class DamageAccumulatorAnim(Animation):
    def __init__(self, gamedata, manager, name, ref, textures):
        super().__init__(gamedata, manager, name, ref)
        
        self.sprite = AnimatedSprite(gamedata, textures, frame_duration=4)
        
        self.current_width = self.gamedata.screen_x * 0.05
        self.current_height = self.gamedata.screen_x * 0.05
        self.basic_widht = self.current_width
        self.basic_height = self.current_height
        self.current_damage = 0
        
        self.last_rendered_damage = None
        self.damage_texture = None
        
        # --- Новые поля для полета ---
        self.flying = False
        self.is_finished = False
        self.progress = 0.0
        self.speed = 1.5
        
        # Точки для кривой Безье (P0 - старт, P1 - пик дуги, P2 - цель)
        self.p0 = (0, 0)
        self.p1 = (0, 0) 
        self.p2 = (0, 0)
        
        # Текущие координаты (для отрисовки в полете)
        self.draw_x = 0
        self.draw_y = 0

        
    def add_damage(self, value):
        self.current_damage += value
        self.current_width = self.basic_widht + (math.sqrt (self.current_damage) *2)
        self.current_height =self.basic_height + ( math.sqrt (self.current_damage) *2)
        self.last_rendered_damage = None 

    def launch(self, target_player, duration=1.5):
        self.flying = True
        self.target_player = target_player
        
        self.flight_duration = duration
        self.time_flying = 0.0
        
        # P0: Старт (центр текущего игрока)
        self.draw_x = self.ref.x + self.ref.width // 2
        self.draw_y = self.ref.y + self.ref.height // 2
        self.p0 = (self.draw_x, self.draw_y)
        
        # P2: Финиш (центр врага)
        target_icon = target_player.char_icon
        tx = target_icon.x + target_icon.width // 2
        ty = target_icon.y + target_icon.height // 2
        self.p2 = (tx, ty)
        
        # P1: Контрольная точка (середина + смещение)
        mid_x = (self.p0[0] + tx) // 2
        mid_y = (self.p0[1] + ty) // 2
        
        # === МАГИЯ ДУГИ ===

        

        arc_offset_x = self.gamedata.screen_x * 0.15

            
        # Добавляем смещение по X к контрольной точке
        p1_x = mid_x + arc_offset_x 
        
        # По Y поднимаем точку выше середины (чем выше, тем острее дуга)
        p1_y = mid_y - 150 
        
        self.p1 = (p1_x, p1_y)
        
        self.ref = None  
    def update(self):
        self.sprite.update()
        
        if self.flying:
            dt = self.gamedata.dtmt
            
            self.time_flying += dt
            
            # === ЛОГИКА МИРАЖЕЙ (СЛЕДОВ) ===
            # Добавляем таймер для спавна следов
            if not hasattr(self, 'trail_timer'): self.trail_timer = 0
            self.trail_timer += dt
            
            if self.trail_timer >= 3: # Каждые 3 тика создавать след
                self.trail_timer = 0
                
                # Создаем мираж текущей текстуры и позиции
                # Важно: берем ТЕКУЩУЮ текстуру из спрайта
                current_tex = self.sprite.get_current_texture()
                
                trail = TrailFadeAnim(
                    self.gamedata, 
                    self.anim_manager, 
                    current_tex, 
                    self.draw_x, 
                    self.draw_y, 
                    self.current_width, 
                    self.current_height,
                    duration=15 # След живет 15 тиков
                )
                # Кидаешь в свободную очередь
                self.anim_manager.add(trail, is_free=True)
            # =============================

            progress = self.time_flying / (self.flight_duration * 60)
            
            if progress >= 1.0:
                self.progress = 1.0
                self.is_finished = True
                
                # ... (логика попадания) ...
                icon = self.target_player.char_icon
                icon.anim_health -= self.current_damage
                icon.update_health_texture()

                # Создаем поверхность с оранжевым квадратом
                particle_size = int(self.current_width *0.12)  # 2% от ширины экрана

                surf = pygame.Surface((20, 20), pygame.SRCALPHA)
                surf.fill((255, 128, 0))  # оранжевый (можно менять оттенок)

                # Конвертируем в текстуру через твой video.Texture
                orange_texture = video.Texture.from_surface(self.gamedata.renderer, surf)


                particle_anim = ParticleAnimation(
                    gamedata=self.gamedata,
                    manager=self.anim_manager,
                    name="hit_particles",
                    ref=self.target_player.char_icon,
                    textures=[orange_texture],  # список с одной текстурой
                    count=10,
                    eternal=False,
                    width=particle_size,  # размер совпадает с размером поверхности
                    height=particle_size,
                    need_rotating=True,
                    rotation_speed=2.0,
                    antialpha=3
                )
                self.anim_manager.add(particle_anim, is_free=True)

                popup = TextPopupAnim(
                    self.gamedata, self.anim_manager, "hit_text",
                    ref=self.target_player.char_icon, 
                    value=-self.current_damage,
                    mode='damage'
                )
                self.anim_manager.add(popup, is_free=True)
                shake = ShakeAnim(
                    gamedata=self.gamedata,
                    manager=self.anim_manager,
                    name="hit_shake",
                    ref=self.target_player.char_icon,
                    duration=0.3 + (self.current_damage ** 0.75)/18,  # полсекунды тряски
                    power=5 + (self.current_damage ** 0.75)/7,       # амплитуда 8 пикселей
                    speed=1.0
                )
                self.anim_manager.add(shake, is_free=True)

            else:
                self.progress = progress

            # Расчет координат
            t = self.progress
            x = (1-t)**2 * self.p0[0] + 2*(1-t)*t * self.p1[0] + t**2 * self.p2[0]
            y = (1-t)**2 * self.p0[1] + 2*(1-t)*t * self.p1[1] + t**2 * self.p2[1]
            
            self.draw_x = x
            self.draw_y = y
        else:
            pass

    def draw(self):
        # Если летим, берем координаты из self.draw_x/y
        # Если стоим, берем из self.ref
        if self.flying:
            cx = self.draw_x
            cy = self.draw_y
        elif self.ref:
            cx = self.ref.x + self.ref.width // 2
            cy = self.ref.y + self.ref.height // 2
        else:
            return # Некуда рисовать

        # Рисуем спрайт
        self.sprite.draw(cx, cy, self.current_width, self.current_height)
        
        # Рисуем текст
        if self.current_damage != self.last_rendered_damage:
            
            surf = self.gamedata.font3.render(str(self.current_damage), True, (255, 255, 255))
            self.damage_texture = video.Texture.from_surface(self.gamedata.renderer, surf)
            self.last_rendered_damage = self.current_damage
            
        if self.damage_texture:

             self.damage_texture.draw(
                dstrect=(int(cx - self.damage_texture.width // 2), 
                         int(cy - self.damage_texture.height // 2), 
                         self.damage_texture.width, 
                         self.damage_texture.height)
            )


    
class WaveAnimation(Animation):
    def __init__(self, gamedata, manager, name, ref, texture, max_radius=150, expand_speed=5, duration=1.0):
        super().__init__(gamedata, manager, name, ref)
        
        self.texture = texture
        self.max_radius = max_radius      # Максимальный радиус в пикселях
        self.expand_speed = expand_speed  # Пикселей в тик (при dtmt=1)
        self.current_radius = 0
        self.alpha = 255
        self.is_finished = False
        
        # Если нужно ограничение по времени, а не только по радиусу
        # Но для простоты оставим как было: растет пока не достигнет максимума

    def update(self):
        dtmt = self.gamedata.dtmt
        self.current_radius += self.expand_speed * dtmt
        
        # Затухание
        progress = self.current_radius / self.max_radius
        self.alpha = 255 * (1 - progress)
        
        if self.current_radius >= self.max_radius:
            self.is_finished = True

    def draw(self):
        # Центр карты
        cx = self.ref.x + self.ref.width // 2
        cy = self.ref.y + self.ref.height // 2
        
        size = int(self.current_radius * 2)
        
        self.texture.alpha = int(max(0, self.alpha))
        self.texture.draw(
            dstrect=(int(cx - size // 2), int(cy - size // 2), size, size)
        )
        self.texture.alpha = 255
class ParticleAnimation(Animation):
    def __init__(self, gamedata, manager, name, ref, textures=None, 
                 count=10, eternal=False, spawn_delay=30, 
                 width=20, height=20, need_rotating=True, rotation_speed=2.0, antialpha=3):
        
        super().__init__(gamedata, manager, name, ref)
        
        self.textures = textures if textures else []
        self.particles = []
        
        self.count = count
        self.eternal = eternal
        self.spawn_delay = spawn_delay
        self.spawn_timer = 0.0
        
        self.p_width = width
        self.p_height = height
        self.antialpha = antialpha
        
        self.need_rotating = need_rotating
        self.rotation_speed = rotation_speed
        self.is_finished = False
        
        # Сразу спавним начальную пачку частиц
        for _ in range(self.count):
            self.spawn_particle()

    def delete_particle(self, particle):
        if particle in self.particles:
            self.particles.remove(particle)

    def spawn_particle(self):
        if not self.textures:
            return

        angle_dir = random.uniform(0, math.pi * 2)
        speed = random.uniform(8.0, 10.0) # Скорость в пикселях за тик
        
        start_angle = random.uniform(0, 360) if self.need_rotating else 0

        p = Particle(
            gamedata=self.gamedata,
            texture=random.choice(self.textures),
            alpha=255,
            speed_x=math.cos(angle_dir) * speed,
            speed_y=math.sin(angle_dir) * speed,
            antialpha=self.antialpha,
            animation=self,
            width=self.p_width,
            height=self.p_height,
            angle=start_angle
        )
        self.particles.append(p)

    def update(self):
        dtmt = self.gamedata.dtmt
        
        # Логика вечного спавна
        if self.eternal:
            self.spawn_timer += dtmt
            if self.spawn_timer >= self.spawn_delay:
                self.spawn_particle()
                self.spawn_timer = 0

        # Обновление частиц
        for p in self.particles[:]:
            p.update()

        # Условие завершения
        if not self.eternal and len(self.particles) == 0:
            self.is_finished = True

    def draw(self):
        # Центр референса (карты, слота, чего угодно с x,y,width,height)
        cx = self.ref.x + self.ref.width // 2
        cy = self.ref.y + self.ref.height // 2
        
        for p in self.particles:
            p.draw(cx, cy)

class ProjectileAnim(Animation):
    def __init__(self, gamedata, manager, name, start_card, target_icon, 
                 image_key=None, width=0, height=0, speed=15, 
                 value=0, on_end_value=None):
        super().__init__(gamedata, manager, name)
        self.ref = start_card # Гангстер
        self.target = target_icon
        
        # Данные об уроне
        self.value = value
        self.on_end_value = on_end_value
        
        try:
            self.texture = self.gamedata.текстуры['proj'][image_key]
        except:
            raise Exception('Не указан ключ текстуры прожектайла')
        
        # Стартуем из центра СЛОТА карты (так точнее, если карта дрожит)
        self.x = start_card.hand_slot.x + start_card.width // 2 # self.x = start_card.hand_slot.x + start_card.width // 2 AttributeError: 'NoneType' object has no attribute 'x' ЫЫЫЫЫ редкий баг?
        self.y = start_card.hand_slot.y + start_card.height // 2
        
        dx = self.target.center_x - self.x
        dy = self.target.center_y - self.y
        self.angle = math.degrees(math.atan2(dy, dx))
        
        # Размеры пули
        self.width = width if width else int(self.gamedata.screen_x * 0.015)
        self.height = height if height else int(self.gamedata.screen_x * 0.015)
        
        self.speed = speed
        self.is_finished = False

    def update(self):
        dt = self.gamedata.dtmt
        dx = self.target.center_x - self.x
        dy = self.target.center_y - self.y
        dist = math.sqrt(dx**2 + dy**2)
        
        if dist < self.speed * dt:
            self.x = self.target.center_x
            self.y = self.target.center_y
            self.is_finished = True
            
            # МОМЕНТ УДАРА: 
            # Передаем итоговое здоровье в иконку персонажа, чтобы кеш обновился
            if self.target and self.on_end_value is not None:
                
                self.target.anim_health = self.on_end_value
                popup = TextPopupAnim(
                self.gamedata, self.anim_manager, "hit_text",
                ref=self.target, value=-self.value
                )
                self.anim_manager.add(popup, is_free=True)
        else:
            self.x += (dx / dist) * self.speed * dt
            self.y += (dy / dist) * self.speed * dt

    def draw(self):
        w, h = self.width, self.height
        self.texture.draw(
            dstrect=(self.x - w//2, self.y - h//2, w, h),
            angle=self.angle
        )
class FadeAnimation(Animation):
    def __init__(self, gamedata, manager, name, ref, image_key, 
                 width=None, height=None, duration=500, start_alpha=255, end_alpha=0, speed=1.0):
        super().__init__(gamedata, manager, name)
        
        self.ref = ref # Карта или объект, над которым появляется эффект
        self.image_key = image_key # Ключ для Gamedata.текстуры['effects'][image_key]
        self.speed = speed
        
        # Берем текстуру из Gamedata
        # Предполагаем, что эффекты хранятся в self.gamedata.текстуры['effects']
        self.texture = self.gamedata.текстуры['effects'][self.image_key] 
        
        # Определяем размер
        # Если не заданы, берем размеры референсного объекта
        self.width = width if width is not None else ref.width
        self.height = height if height is not None else ref.height
        
        # Центр референсного объекта (цели)
        self.center_x = ref.x + ref.width // 2
        self.center_y = ref.y + ref.height // 2
        
        # Позиция для отрисовки (верхний левый угол, центрированный)
        self.draw_x = self.center_x - self.width // 2
        self.draw_y = self.center_y - self.height // 2
        
        self.start_alpha = start_alpha
        self.end_alpha = end_alpha
        self.current_alpha = float(start_alpha)
        
        self.duration = duration # Длительность в миллисекундах
        self.time_elapsed = 0.0
        
        self.is_finished = False

    def update(self):
        dt = self.gamedata.dtmt
        # Умножаем дельту времени на скорость. 
        # Скорость 2.0 -> время летит в два раза быстрее -> анимация в 2 раза короче.
        self.time_elapsed += dt * self.speed 

        # Теперь прогресс всегда считается от фиксированного duration
        progress = self.time_elapsed / self.duration

        if progress >= 1.0:
            self.current_alpha = 0.0
            self.is_finished = True
        else:
            self.current_alpha = 255 * (1.0 - progress)

        # Центрирование
        cx = self.ref.x + self.ref.width // 2
        cy = self.ref.y + self.ref.height // 2
        self.draw_x = cx - self.width // 2
        self.draw_y = cy - self.height // 2


    def draw(self):
        if self.is_finished or self.current_alpha <= 0:
            return

        self.texture.alpha = int(self.current_alpha)
        self.texture.draw(dstrect=(int(self.draw_x), int(self.draw_y), self.width, self.height))

class TrailFadeAnim(Animation):
    def __init__(self, gamedata, manager, texture, x, y, width, height, duration=20):
        super().__init__(gamedata, manager, "trail")
        
        self.texture = texture # Текстура текущего кадра шара
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        self.duration = duration # Время жизни в тиках (при 60фпс)
        self.time_elapsed = 0.0
        self.alpha = 255
        self.is_finished = False

    def update(self):
        dt = self.gamedata.dtmt
        self.time_elapsed += dt
        
        # Линейное затухание
        progress = self.time_elapsed / self.duration
        self.alpha = 255 * (1.0 - progress)
        
        if progress >= 1.0:
            self.is_finished = True

    def draw(self):
        if self.is_finished or self.alpha <= 0:
            return
            
        self.texture.alpha = int(max(0, self.alpha))
        self.texture.draw(
            dstrect=(int(self.x - self.width // 2), 
                     int(self.y - self.height // 2), 
                     int(self.width), 
                     int(self.height))
        )
        # Возвращаем альфу, так как текстура может использоваться основным шаром
        self.texture.alpha = 255 

class ShakeAnim(Animation):
    def __init__(self, gamedata, manager, name, ref, duration=0.5, power=5, speed=1.0, fade_out=True):
        super().__init__(gamedata, manager, name, ref)
        
        self.duration = duration * 60  # Только одна длительность в тиках
        self.max_power = power
        self.power = power
        self.speed = speed
        self.fade_out = fade_out  # Флаг затухания
        
        self.time_elapsed = 0.0
        self.is_finished = False
        
        self.start_x = ref.x
        self.start_y = ref.y

    def update(self):
        dt = self.gamedata.dtmt
        self.time_elapsed += dt

        if self.time_elapsed >= self.duration:
            self.ref.x = self.start_x
            self.ref.y = self.start_y
            self.is_finished = True
        else:
            # Если включен fade_out - уменьшаем силу тряски пропорционально времени
            if self.fade_out:
                progress = self.time_elapsed / self.duration  # от 0 до 1
                current_power = self.max_power * (1 - progress)  # линейно убывает
            else:
                current_power = self.max_power
            
            self.ref.x = self.start_x + random.uniform(-current_power, current_power)
            self.ref.y = self.start_y + random.uniform(-current_power, current_power)

    def draw(self):
        # Анимация модификатор, ничего не рисует
        pass
class ScalePulseAnim(Animation):
    def __init__(self, gamedata, manager, name, ref, target_scale=1.2, speed=0.01):
        super().__init__(gamedata, manager, name, ref)
        
        self.target_scale = target_scale
        self.speed = speed
        
        self.current_scale = 1.0
        self.state = 'up' 
        self.is_finished = False
        
        # Запоминаем базовые размеры (на всякий случай, если их нет)
        self.base_width = ref.base_widht
        self.base_height = ref.base_height



        
        # 1. ОТКЛЮЧАЕМ ПРИВЯЗКУ К СЛОТУ
        # Чтобы draw() не пытался вернуть карту на место
        self.was_linked = False
        if hasattr(self.ref, 'visual_link_to_slot'):
            self.was_linked = self.ref.visual_link_to_slot
            self.ref.visual_link_to_slot = False

    def update(self):
        self.ref.visual_link_to_slot = False
        dt = self.gamedata.dtmt
        
        # Запоминаем текущий размер до изменения
        old_w = self.ref.width
        old_h = self.ref.height
        
        # --- Логика анимации ---
        if self.state == 'up':
            self.current_scale += self.speed * dt
            if self.current_scale >= self.target_scale:
                self.current_scale = self.target_scale
                self.state = 'down'
                
        elif self.state == 'down':
            self.current_scale -= self.speed * dt
            if self.current_scale <= 1.0:
                self.current_scale = 1.0
                self.is_finished = True
                
        # --- Применяем размер и СДВИГ ---
        
        new_w = int(self.base_width * self.current_scale)
        new_h = int(self.base_height * self.current_scale)
        
        self.ref.width = new_w
        self.ref.height = new_h
        
        # Магия центрирования:
        # Чтобы карта росла от центра, нужно поднять её X и Y на половину прироста
        # (new_w - old_w) может быть отрицательным при уменьшении, тогда self.x увеличится (сдвинется вправо)
        # что нам и нужно для сохранения центра.
        
        # Но так как мы меняем размер каждый кадр, лучше считать от БАЗОВОЙ позиции
        # Позиция центра: self.center_x
        # Но у нас нет center_x, есть только x (левый край).
        
        # Самый простой способ, если мы не сохраняем center:
        # Сдвигаем на разницу размеров относительно прошлого кадра
        dx = (new_w - old_w) / 2
        dy = (new_h - old_h) / 2


        
        self.ref.x -= dx
        self.ref.y -= dy

        # --- ЗАВЕРШЕНИЕ АНИМАЦИИ ---
        if self.is_finished:
            # Возвращаем точный размер
            self.ref.width = self.base_width
            self.ref.height = self.base_height
            
            # 2. ВОЗВРАЩАЕМ ПРИВЯЗКУ
            if self.was_linked and hasattr(self.ref, 'hand_slot') and self.ref.hand_slot:
                self.ref.visual_link_to_slot = True
                # 3. НАСИЛЬНО СТАВИМ НА МЕСТО (чтобы избежать микросдвигов)
                self.ref.x = self.ref.hand_slot.x
                self.ref.y = self.ref.hand_slot.y

    def draw(self):
        pass


class TextPopupAnim(Animation):
    def __init__(self, gamedata, manager, name, ref=None, value=None, on_end_value=None, 
                 mode='damage', icon_texture=None, 
                 mode_appear=False, duration=2, fade_speed=3, custom_color = None):
        super().__init__(gamedata, manager, name, ref, value, on_end_value)
        
        self.mode = mode
        self.icon_texture = icon_texture 
        self.on_end_value = on_end_value
        self.mode_appear = mode_appear # ФЛАГ РЕЖИМА
        
        # --- Настройки времени ---
        # duration - сколько стоять в полный рост (в секундах)
        self.duration = duration * 60 # Переводим в "тики" (для dtmt)
        self.fade_speed = fade_speed  # Базовая скорость смены альфы

        
        
        # --- Логика текста ---
        if mode == 'damage_multipl':
            color = (255, 215, 0) 
            text_str = f"X{value}"
        elif mode == 'damage_buff':
            color = (100, 255, 100)
            prefix = "+"
            text_str = f"{prefix}{value}"
        else: # damage
            color = (255, 50, 50)
            text_str = str(value)
        

        if custom_color:
            color = custom_color
            
        surf = self.gamedata.font2.render(text_str, True, color)
        self.text_texture = video.Texture.from_surface(self.gamedata.renderer, surf)
        
        # --- Состояние ---
        if self.mode_appear:
            self.phase = 'in' # Фазы: in -> stay -> out
            self.alpha = 0.0
        else:
            self.phase = 'out' # Фазы: out (сразу)
            self.alpha = 255.0
            
        self.stay_timer = 0.0
        
        self.rel_x = random.randint(-15, 15)
        self.rel_y = 0
        self.is_finished = False


    def update(self):



                
        dt = self.gamedata.dtmt
        
        # Обновление значений (как было)
        if self.mode in ['damage_buff','damage_multipl']:
            if hasattr(self.ref, 'anim_damage') and self.on_end_value is not None:
                self.ref.anim_damage = self.on_end_value
        else:

            if hasattr(self.ref, 'anim_health') and self.on_end_value is not None:
                
                self.ref.anim_health = self.on_end_value

        # --- Машина состояний ---
        if self.phase == 'in':
            self.alpha += self.fade_speed * dt
            if self.alpha >= 255:
                self.alpha = 255
                self.phase = 'stay'
                self.stay_timer = 0
                
        elif self.phase == 'stay':
            self.stay_timer += dt
            if self.stay_timer >= self.duration:
                self.phase = 'out'
                
        elif self.phase == 'out':
            self.alpha -= self.fade_speed * dt
            self.rel_y -= 1.0 * dt # Всплытие
            
            if self.alpha <= 0:
                self.alpha = 0
                self.is_finished = True

    def draw(self):
        if not self.ref: return
        
        current_alpha = int(self.alpha)
        self.text_texture.alpha = current_alpha
        if self.icon_texture:
            self.icon_texture.alpha = current_alpha

        # --- Вычисление позиции (с учетом иконки) ---
        center_x = self.ref.x + (self.ref.width // 2)
        start_y = self.ref.y + (self.ref.height // 2) + self.rel_y
        
        total_width = self.text_texture.width
        icon_w = 0
        icon_h = 0
        
        if self.icon_texture:
            icon_w = self.icon_texture.width
            icon_h = self.icon_texture.height
            total_width += icon_w + 5
            
        current_x = center_x - (total_width // 2) + self.rel_x
        current_y = start_y - (self.text_texture.height // 2)
        
        if self.icon_texture:
            # Рисуем иконку
            self.icon_texture.draw(
                dstrect=(
                    int(current_x), 
                    int(current_y + (self.text_texture.height // 2) - (icon_h // 2)), 
                    icon_w, 
                    icon_h
                )
            )
            current_x += icon_w + 5

        # Рисуем текст
        self.text_texture.draw(
            dstrect=(int(current_x), int(current_y), self.text_texture.width, self.text_texture.height)
        )
        
        # Сброс
        self.text_texture.alpha = 255
        if self.icon_texture:
            self.icon_texture.alpha = 255
class AnimationsManager:
    def __init__(self, gamedata):
        self.gamedata = gamedata
        self.queue = deque() # Очередь списков: [ [anim1, anim2], [anim3], [anim4, anim5] ]
        self.current_batch = [] # Текущий активный список анимаций
        self.free_queue = []

    def add(self, anim_or_list, is_free=False):
        # Если анимация свободная, кидаем в независимый список
        if is_free:
            if isinstance(anim_or_list, list):
                self.free_queue.extend(anim_or_list)
            else:
                self.free_queue.append(anim_or_list)
            return

        # Иначе - в основную блокирующую очередь
        if isinstance(anim_or_list, list):
            self.queue.append(anim_or_list)
        else:
            self.queue.append([anim_or_list])

    def update_and_draw(self):
        # 1. ОБРАБОТКА СВОБОДНЫХ АНИМАЦИЙ (всегда и сразу)
        for i in range(len(self.free_queue) - 1, -1, -1):
            anim = self.free_queue[i]
            anim.update()
            anim.draw()
            if anim.is_finished:
                self.free_queue.pop(i)

        # 2. ОБРАБОТКА БЛОКИРУЮЩИХ ПАЧЕК
        if not self.current_batch and self.queue:
            self.current_batch = self.queue.popleft()

        if self.current_batch:
            for i in range(len(self.current_batch) - 1, -1, -1):
                anim = self.current_batch[i]
                anim.update()
                anim.draw()
                if anim.is_finished:
                    self.current_batch.pop(i)


class AttackSequenceAnim(Animation):
    def __init__(self, gamedata, manager, attacker_player, defender_player, textures):
        super().__init__(gamedata, manager, "attack_sequence")
        
        self.attacker = attacker_player
        self.defender = defender_player
        self.textures = textures
        self.charges_queue = []
        self.current_projectile = None
        
        # Собираем атакующих
        self.attackers = []
        for slot in attacker_player.board_slots:
            if slot.current_card and slot.current_card.card_data.damage > 0:
                self.attackers.append(slot.current_card)
        
        # Состояния
        self.state = 'init'
        
        # Текущие активные объекты (чтобы их update и draw вызывались)
        self.accumulator = None
        self.current_anim = None # Тут будет или ChargeBall или Projectile
        
        self.is_finished = False

    def update(self):
        dtmt = self.gamedata.dtmt
        
        # --- 1. ВСЕГДА ОБНОВЛЯЕМ НАКОПИТЕЛЬ ---
        if self.accumulator:
            self.accumulator.update()
            # Если накопитель закончил полет (финал) -> конец всему
            if self.accumulator.is_finished:
                self.is_finished = True
                return

        # --- 2. МАШИНА СОСТОЯНИЙ ---
        
        if self.state == 'init':
            # Создаем накопитель на АТАКУЮЩЕМ (себе)
            self.accumulator = DamageAccumulatorAnim(
                self.gamedata, self.anim_manager, "acc", 
                ref=self.attacker.char_icon, 
                textures=self.textures
            )
            self.state = 'spawning_phase'
            self.timer = 0
            
        elif self.state == 'spawning_phase':
            # ФАЗА 1: Последовательное появление шаров на существах
            
            # Обновляем уже созданные шары (анимация горения)
            for charge in self.charges_queue:
                charge.update()
            
            self.timer += dtmt
            if self.timer >= 5: # Пауза между появлениями
                self.timer = 0
                
                if self.attackers:
                    card = self.attackers.pop(0)
                    dmg = card.card_data.damage
                    
                    # Создаем шар (он просто висит)
                    charge = ChargeBallAnim(
                        self.gamedata, self.anim_manager, 
                        card,  dmg, self.textures
                    )
                    self.charges_queue.append(charge)
                else:
                    # Все шары созданы -> переходим к стрельбе
                    self.state = 'firing_phase'
                    self.timer = 0
            
        elif self.state == 'firing_phase':
            # ФАЗА 2: Последовательная стрельба
            
            # Обновляем шары, которые еще висят (анимация)
            for charge in self.charges_queue:
                charge.update()
            
            # Обновляем текущий летящий снаряд
            if self.current_projectile:
                self.current_projectile.update()
                
                if self.current_projectile.is_finished:
                    # Снаряд долетел до накопителя
                    self.accumulator.add_damage(self.current_projectile.damage)
                    self.current_projectile = None
                    self.timer = 0 # Сброс таймера перед следующим выстрелом
            
            # Если снаряда нет, проверяем, кого еще не выстрелили
            if not self.current_projectile:
                self.timer += dtmt
                
                # Маленькая пауза между выстрелами
                if self.timer >= 3: 
                    self.timer = 0
                    
                    if self.charges_queue:
                        # Берем первый шар из очереди
                        charge = self.charges_queue.pop(0)
                        
                        # Превращаем его в снаряд
                        self.current_projectile = CreatureProjectileAnim(
                            self.gamedata, self.anim_manager, "proj",
                            charge.source, 
                            self.attacker.char_icon, # Летит в шар атакующего
                            charge.damage, 
                            self.textures
                        )
                        # Шар на карте больше не нужен (он "превратился")
                        charge.is_finished = True 
                    else:
                        # Все выстрелили -> ФИНАЛ
                        self.state = 'launch_final'

        elif self.state == 'launch_final':
            # ФАЗА 3: Полет накопителя к противнику
            if not self.accumulator.flying:
                self.accumulator.launch(self.defender, duration=1.0)

    def draw(self):
        # 1. Накопитель
        if self.accumulator:
            self.accumulator.draw()
            
        # 2. Шары на карте (те, что еще стоят в очереди)
        for charge in self.charges_queue:
            charge.draw()
            
        # 3. Летящий снаряд
        if self.current_projectile:
            self.current_projectile.draw()
class CardDrawAnim(Animation):
    def __init__(self, gamedata, manager, card, target_slot):
        super().__init__(gamedata, manager, "card_draw")
        self.card = card
        self.slot = target_slot
        self.card.is_animated = True
        # 1. Начальная позиция (за экраном справа)
        self.card.x = gamedata.screen_x + 100
        self.card.y = gamedata.screen_y * 0.8
        self.card.visible = True
        self.card.visual_link_to_slot = False
        
        # 2. Цель первого этапа (центр показа)
        self.show_x = gamedata.screen_x * 0.8
        self.show_y = gamedata.screen_y * 0.7
        
        # Тайминги
        self.state = "flying_to_show" # flying_to_show -> pause -> flying_to_slot
        self.pause_timer = 500 # 0.5 сек
        self.is_finished = False

    def update(self):
      #  self.card.visual_link_to_slot = False
        dt = self.gamedata.dtmt
        
        if self.state == "flying_to_show":
            # Летим к точке показа
            dx = self.show_x - self.card.x
            dy = self.show_y - self.card.y
            dist = math.sqrt(dx**2 + dy**2)
            
            speed = 17.0 * dt
            if dist  < speed * 2:
                self.card.x, self.card.y = self.show_x, self.show_y
                self.state = "pause"
            else:
                self.card.x += (dx / dist) * speed
                self.card.y += (dy / dist) * speed

            if self.card.scale < 1.1:
                self.card.scale += 0.02 * dt
            
            # Увеличение до 110% (условно меняем ширину/высоту карты)
            # Если у тебя в CardInstance есть scale, меняй его. Если нет - напрямую:
            self.card.width = int(self.gamedata.basic_card_width * 1.1)
            self.card.height = int(self.gamedata.basic_card_height * 1.1)

        elif self.state == "pause":
            self.pause_timer -= 16 * dt # Примерно на дельту
            if self.pause_timer <= 0:
                self.state = "flying_to_slot"

        elif self.state == "flying_to_slot":
            # Возвращаем размер к обычному
            self.card.width = self.gamedata.basic_card_width
            self.card.height = self.gamedata.basic_card_height
            
            # Летим в слот
            dx = self.slot.x - self.card.x
            dy = self.slot.y - self.card.y
            dist = math.sqrt(dx**2 + dy**2)
            
            # Скорость пропорциональна расстоянию (чем дальше, тем быстрее)
            speed = (dist * 0.25) * dt + 5.0

            if self.card.scale > 1.0:
                self.card.scale -= 0.02 * dt
            
            if dist < speed:
                self.card.x, self.card.y = self.slot.x, self.slot.y
                self.is_finished = True
                self.card.visual_link_to_slot = True
                self.card.scale = 1.0
                self.card.is_animated = False  # <--- ВОТ
            else:
                self.card.x += (dx / dist) * speed
                self.card.y += (dy / dist) * speed

    def draw(self):
        # Сама анимация ничего не рисует! 
        # Она только двигает self.card.x/y. 
        # Карта нарисуется сама в общем цикле отрисовки, так как card.visible = True
        pass
class AuraListDisplay:
    def __init__(self, gamedata, player_auras_list):
        self.gamedata = gamedata
        self.auras = player_auras_list # Список объектов Effect (аур)
        
        self.alpha = 0
        self.dying = False # Флаг "умирания"
        
        # Параметры отображения
        self.card_w = self.gamedata.basic_card_width 
        self.card_h = self.gamedata.basic_card_height
        self.gap = self.gamedata.screen_x * 0.02
        
        # Создаем VisualCard для каждой ауры
        self.visual_cards = []
        for effect in self.auras:
            # Берем карту из эффекта
            v_card_inst = effect.visual_card # Это CardInstance
            if v_card_inst:
                # Создаем VisualCard. Координаты X/Y пока 0, рассчитаем в draw
                vc = VisualCard(
                    gamedata, v_card_inst.card_data, 
                    0, 0, 
                    self.card_w, self.card_h
                )
                self.visual_cards.append(vc)

    def update(self):
        dt = self.gamedata.dtmt
        
        if self.dying:
            self.alpha -= 25 * dt
            if self.alpha <= 0:
                self.alpha = 0
                # Сообщаем Game, что мы готовы к удалению (через return True, например)
                return True # Signal to delete
        else:
            if self.alpha < 255:
                self.alpha = min(255, self.alpha + 25 * dt)
        
        return False

    def draw(self):
        # === МАГИЯ ЦЕНТРИРОВАНИЯ ===
        n = len(self.visual_cards)
        if n == 0: return
        
        total_width = n * self.card_w + (n - 1) * self.gap
        start_x = (self.gamedata.screen_x - total_width) // 2
        
        # Y позиция (центр экрана)
        center_y = (self.gamedata.screen_y // 3) - (self.card_h // 2)
        
        # Обновляем координаты и рисуем
        current_x = start_x
        for vc in self.visual_cards:
            vc.x = current_x
            vc.y = center_y
            vc.alpha = int(self.alpha)
            vc.draw()
            current_x += self.card_w + self.gap
class AuraCardShowAnim(Animation):
    def __init__(self, gamedata, manager, card_instance, wait_time=1.0, linked_anims=None):
        super().__init__(gamedata, manager, "aura_show")
        
        # Размер карты
        card_w = self.gamedata.basic_card_width 
        card_h = self.gamedata.basic_card_height
        
        # Позиция
        card_x = (gamedata.screen_x // 2) - (card_w // 2)
        card_y = (gamedata.screen_y // 3) - (card_h // 2)
        
        self.visual_card = VisualCard(
            gamedata=gamedata,
            card_data=card_instance.card_data,
            x=card_x,
            y=card_y,
            width=card_w,
            height=card_h,
            alpha=0
        )
        
        # Настройки времени
        self.wait_time = wait_time  # Теперь в секундах (по умолчанию 1.0)
        self.current_wait = 0.0
        
        self.linked_anims = linked_anims if linked_anims else []
        self.is_finished = False

    def update(self):
        dt = self.gamedata.dtmt # Твой множитель дельты
        
        # Плавное появление (alpha)
        if self.visual_card.alpha < 255:
            # Скорость появления тоже можно вынести в init, если покажется медленным
            self.visual_card.alpha = min(255, self.visual_card.alpha + 15 * dt)
        
        # Логика ожидания после появления
        else:
            # Накапливаем время (в попугаях dtmt, если он завязан на секунды)
            # Если dtmt - это чистая дельта времени в секундах, то:
            self.current_wait += dt / 120.0 # Делим на 60, если твой dtmt обычно равен 1.0 при 60 FPS
            
            if self.current_wait >= self.wait_time:
                if not self.linked_anims or all(a.is_finished for a in self.linked_anims):
                    self.is_finished = True

    def draw(self):
        self.visual_card.draw()

