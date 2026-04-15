import pygame
from pygame._sdl2 import video
import random
from cards_data import CardFactory
import copy
import math
import textwrap
class ChooseContext:
    def __init__(self, card, effect, tags=None, ally_or_enemy_targets='all', target_types=None, target_pos_types='board'):
        self.source_card = card
        self.effect = effect
        self.gamedata = card.gamedata
        
        self.tags = tags or [] # ['паук']
        self.ally_or_enemy_targets = ally_or_enemy_targets # 'allies', 'enemies', 'all'
        self.target_types = target_types or [] # ['card_instance', 'player']
        self.target_pos_types = target_pos_types # 'board', 'hand', 'all'

    def is_valid_target(self, target):
        if not target:
            return False

        # 1. target_pos_types (board, hand, all)
        # Проверяем только для карт, так как игрок всегда "на столе"
        if target.object_type == 'card_instance':
            if self.target_pos_types != 'all':
                cards_in_hand = target.player.hand.get_cards()
                target_in_hand = target in cards_in_hand
                
                if self.target_pos_types == 'board' and target_in_hand:
                    return False
                if self.target_pos_types == 'hand' and not target_in_hand:
                    return False

        # 2. ally_or_enemy_targets (allies, enemies, all)
        if self.ally_or_enemy_targets != 'all':
            if target.object_type == 'player':
                is_ally = (target == self.source_card.player)
            else:  # card_instance
                is_ally = (target.player == self.source_card.player)

            if self.ally_or_enemy_targets == 'allies' and not is_ally:
                return False
            if self.ally_or_enemy_targets == 'enemies' and is_ally:
                return False

        # 3. target_types (список, например ['card_instance', 'player'])
        if self.target_types and self.target_types != ['']:
            if target.object_type not in self.target_types:
                return False

        # 4. tags (проверка через пересечение множеств)
        # Работает и для Player, если ты добавил ему self.tags = []
        if self.tags:
            # Берем теги из card_data для карт или напрямую из объекта для Player
            t_tags = getattr(target, 'tags', [])
            if target.object_type == 'card_instance':
                t_tags = getattr(target.card_data, 'tags', [])
            
            # Если нет ни одного общего тега — цель не валидна
            if not (set(self.tags) & set(t_tags)):
                return False

        # Если прошли все 4 фильтра — цель наша!
        return True

    def apply_effect(self, target):
        # Вызываем логику эффекта
        self.effect.trigger_on_choose_effects(target)
        
        # Удаляем из очереди
        self.gamedata.active_choose_effects.remove(self)
            
        # Если очередь пуста, карта считается полностью разыгранной
        if len(self.gamedata.active_choose_effects) == 0:
            # Важно: вызываем play_card у исходной карты
            self.source_card.play_card(self.gamedata.game.years_line)


class CardInstance:
    def __init__(self, gamedata, player, name, card_data=None, noeffects=False):
        self.gamedata = gamedata
        self.object_type = "card_instance"
        self.is_animated = False
        
        if card_data:
            self.card_data = card_data
        else:
            # Убедись, что CardFactory доступен в этой области видимости
            self.card_data = CardFactory.create_card(name, gamedata, self.gamedata.game)
            
        self.player = player
        self.x = None
        self.y = None
        self.visible = False
        self.name = name

        if not noeffects:
            self.effects = self.gamedata.effect_mapping.get_effects_for_card(
                name, self, self.player
            )
            self.card_data.effects = self.effects
            
        self.texture = self.gamedata.текстуры["cards"][self.card_data.name]
        
        self.width = self.gamedata.basic_card_width
        self.height = self.gamedata.basic_card_height
        self.base_width = self.width
        self.base_height = self.height
        
        self.hand_slot = None
        self.event_title_key = None
        self.visual_link_to_slot = True
        self.visual_link_to_slot_y = True
        
        # Убрано всё связанное с уроном (damage_texture и т.д.)
        
        self.speed_mult = 2
        self.last_rendered_cost = -1
        self.cost_texture = None
        
        # Убран anim_damage
        self.anim_cost = self.card_data.cost
        
        self.scale = 1.0
        self.anim_scale = 1.0
        self.name_texture = None

    def _update_name_texture(self):
        if self.name_texture:
            return
        name_key = f"{self.card_data.name}_name"
        display_name = self.gamedata.chosen_language.get(name_key, self.card_data.name)

        display_name = textwrap.fill (display_name, 12)
        
        text_surface = self.gamedata.font4.render(display_name, True, (255, 255, 255))
        self.name_texture = video.Texture.from_surface(self.gamedata.renderer, text_surface)

    def _update_cost_texture(self):
        """Создает текстуру текста, если стоимость изменилась"""
        current_cost = self.card_data.cost

        if current_cost != self.last_rendered_cost:
            text_surface = self.gamedata.font6.render(
                str(current_cost),
                True,
                (171, 171, 171),  # Желтый цвет для стоимости
            )

            self.cost_texture = video.Texture.from_surface(
                self.gamedata.renderer, text_surface
            )

            self.last_rendered_cost = current_cost

            self.cost_tw = self.cost_texture.width
            self.cost_th = self.cost_texture.height

            # Позиция: левый верхний угол (как было в оригинале после правок)
            self.cost_offset_x = 5
            self.cost_offset_y = 5 # Чуть изменил на верхний левый для единообразия, или оставь как было

    def draw(self):
        if self.x and self.visible:
            # Логика плавного движения к слоту
            if self.hand_slot and self.visual_link_to_slot:
                if self.x != self.hand_slot.x or self.y != self.hand_slot.y:
                    dx = self.hand_slot.x - self.x
                    dy = self.hand_slot.y - self.y

                    speed = (
                        self.gamedata.screen_x
                        * 0.001
                        * self.gamedata.dtmt
                        * self.speed_mult
                    )
                    if abs(self.x - self.hand_slot.x) <= speed:
                        self.x = self.hand_slot.x
                    else:
                        self.x += speed if dx > 0 else -speed
                    
                    if self.visual_link_to_slot_y:
                        if abs(self.y - self.hand_slot.y) <= speed:
                            self.y = self.hand_slot.y
                        else:
                            self.y += speed if dy > 0 else -speed

            # Рисуем саму карту
            current_w = int(self.width * self.scale)
            current_h = int(self.height * self.scale)

            self.texture.draw(dstrect=(self.x, self.y, current_w, current_h))

            # --- ОТРИСОВКА СТОИМОСТИ (Наверх слева) ---
            if hasattr(self.card_data, "cost"):
                self._update_cost_texture()
                if self.cost_texture:
                    txt_w = int(self.cost_texture.width * self.scale)
                    txt_h = int(self.cost_texture.height * self.scale)
                    padding = 10 * self.scale
                    
                    self.cost_texture.draw(dstrect=(
                        int(self.x + padding),
                        int(self.y + padding),
                        txt_w, txt_h
                    ))
            
            # --- ОТРИСОВКА ИМЕНИ (Внизу по центру) ---
            self._update_name_texture()
            if self.name_texture:
                txt_w_name = int(self.name_texture.width * self.scale)
                txt_h_name = int(self.name_texture.height * self.scale)
                
                self.name_texture.draw(dstrect=(
                    self.x + (current_w - txt_w_name) // 2, 
                    self.y + current_h - txt_h_name - 5, 
                    txt_w_name, 
                    txt_h_name
                ))

    def get_new_effect_on_name(self, effect_name):
        new_effect = self.gamedata.effect_mapping.get_particular_effect(
            effect_name, self, self.player
        )
        same_type_effects = [e for e in self.effects if e.type == new_effect.type]

        if same_type_effects:
            last_order = max(same_type_effects, key=lambda e: e.order).order
        else:
            last_order = 20
        new_effect.order = last_order
        self.effects.append(new_effect)

    def get_new_effect_on_existing_effect(self, effect_ref):
        pass

    def trigger_on_enter_effects(self):
        for effect in self.effects:
            if effect.type == "on enter":
                effect.trigger_effect()

    def trigger_end_of_turn_effects(self):
        for effect in self.effects:
            if effect.type == "at turn end":
                effect.trigger_effect()

    def trigger_spell_effects(self):
        for effect in self.effects:
            if effect.type == "instant_on_play":
                effect.trigger_effect()

    def trigger_on_play(self):
        self.check_choose_effects()

    def check_choose_effects(self, board):
        if self.gamedata.active_choose_effects:
            raise Exception(
                f"как мы можем разыграть карту когда выбираем цели эффекта? {self.gamedata.active_choose_effects}"
            )
        if not self.player.can_afford(self):
            return False
        
        flag = False
        potential_targets = []

        if not self.gamedata.active_choose_effects:
            for effect in self.card_data.effects:
                if effect.subtype == "choosable":
                    if not potential_targets:
                        # Сбор целей: карты на поле (ленте)
                        # Внимание: в новой игре board.slots может быть заменен на board.line.slots
                        if hasattr(board, 'slots'):
                            slots_list = board.slots
                        elif hasattr(board, 'line'): # Если это Years_Line
                            slots_list = board.line.slots if hasattr(board.line, 'slots') else []
                        else:
                            slots_list = []

                        for slot in slots_list:
                            if slot.current_card:
                                potential_targets.append(slot.current_card)
                        
                        # Цель-игрок
                        potential_targets.append(self.player)

                    temp_context = ChooseContext(
                        self,
                        effect,
                        tags=effect.choosable_info["tags"],
                        ally_or_enemy_targets=effect.choosable_info["target_ally_or_enemy_type"],
                        target_types=effect.choosable_info["target_types"],
                        target_pos_types=effect.choosable_info["target_pos_type"],
                    )
                    any_valid_target = any(
                        temp_context.is_valid_target(t) for t in potential_targets
                    )

                    if any_valid_target:
                        self.gamedata.active_choose_effects.append(temp_context)
                        flag = True
        
        if flag:
            return False

        self.play_card(board)
        return True

    def play_card(self, years_line):
        if not self.player.can_afford(self):
            return False
            
        self.player.spend(self)
        self.trigger_spell_effects()
        
        if self.hand_slot:
            self.hand_slot.remove_card()
            
        self.gamedata.game.calculators.update_on_card_play(self.player)
        self.gamedata.game.calculators.trigger_on_card_play(self, self.player)

        if self.card_data.card_type != "spell":
            years_line.commit_action(self)
            self.visual_link_to_slot = True
        # ^^^ Убери второй дублирующийся блок if ниже, который был у тебя в коде

        self.trigger_on_enter_effects()
        self.speed_mult = 1000
        
        # УДАЛЕНО: self.gamedata.game.calculators.calculate_damage(self.player)
        # Теперь урон не считается автоматически в конце хода

    def is_clicked(self, mouse_pos, use_sound=False):
        if (
            self.x <= mouse_pos[0] <= self.x + self.width
            and self.y <= mouse_pos[1] <= self.y + self.height
        ):
            return True
        return False

    def is_under_cursor(self, mouse_pos):
        return (
            self.x < mouse_pos[0] < self.x + self.width
            and self.y < mouse_pos[1] < self.y + self.height
        )


class DeckSamples:
    @staticmethod
    def get_particular_sample(name):
        if name == "базовая":
            return {
                "main_deck": ["сбор_налогов"] * 10
                + ["казнь_преступника"] * 5
                + ["укрепление_границ"] * 5
                + ['совет_маршала'] * 5

                + ['строительство_колодцев'] * 5
                + ['роспуск_наёмников'] * 5
                + ['экономическая_изоляция'] * 5
            }
        elif name == "все_карты":
            # Все 5 карт в игре по 5 штук каждая
            return {
                "main_deck": ["сбор_налогов"] * 5
                + ["казнь_преступника"] * 5
                + ["военные_сборы"] * 5
                + ["торговый_караван"] * 5
                + ["регулирование_рынка"] * 5
                + ['укрепление_границ'] * 5
                + ['дипломатическая_миссия'] * 5
                + ['совет_казначея'] * 5
                + ['совет_канцлера'] * 5
                + ['строительство_колодцев'] * 5
                + ['совет_маршала'] * 5
                + ['роспуск_наёмников'] * 5
                + ['девальвация'] * 5
                + ['экономическая_изоляция'] * 5
            }


class DeckNameList:
    def __init__(self, gamedata, player):
        self.gamedata = gamedata
        self.player = player
        self.list = DeckSamples.get_particular_sample("все_карты")


class Deck:
    def __init__(self, player, card_names_main=None):
        self.player = player
        self.gamedata = player.gamedata

        # Это наши "чертежи" (статичные данные карт) - только основная колода
        self.main_static_cards_data = []

        # Активная колода в матче (объекты CardInstance)
        self.active_match_deck = []

        # Список имен "умерших" или разыгранных карт для будущих механик
        self.dead_cards_names = []

        if card_names_main:
            self.initialize_with_cards(card_names_main)

    def initialize_with_cards(self, card_names_main):
        """Создает базовые чертежи карт один раз при создании колоды игрока"""
        for name in card_names_main:
            card = CardFactory.create_card(
                name,
                self.gamedata,
                self.gamedata.game,
            )
            self.main_static_cards_data.append(card)

    def create_deck_on_match_start(self):
        """Генерирует новые объекты CardInstance из чертежей в начале матча"""
        self.active_match_deck = []
        for data in self.main_static_cards_data:
            # Создаем уникальный объект карты для этого матча
            card_inst = CardInstance(
                self.gamedata, self.player, name=data.name, card_data=data
            )
            self.active_match_deck.append(card_inst)
        random.shuffle(self.active_match_deck)

    def draw(self, count=1):
        """Берет карты. Если колода пуста — респавнит её заново"""
        drawn = []
        for _ in range(count):
            if not self.active_match_deck:
                print("Колода пуста! Респавним из чертежей...")
                self.create_deck_on_match_start()
                if not self.active_match_deck:  # Если чертежей вдруг нет
                    raise ValueError ('Колода не смогла заспавнится')

            card = self.active_match_deck.pop()
            drawn.append(card)
        return drawn

    def add_to_dead_pool(self, card_instance):
        """Запоминаем имя карты для возможного воскрешения или статистики"""
        self.dead_cards_names.append(card_instance.name)

    def card_count(self):
        return len(self.active_match_deck)
    
class Camera:
    def __init__(self, gamedata):
        self.gamedata = gamedata
        self.offset_x = 0
        self.target_offset_x = 0
        self.active_dragging = False
        

        self.is_dragging = False
        self.last_mouse_x = 0
        # Настройки плавности
        self.speed = 0.1  # Чем меньше число, тем плавнее (0.01 - очень медленно, 1.0 - мгновенно)
        self.dragging = False
        self.last_mouse_x = 0
    def set_bounds(self, rect):
        """Обновляет границы зоны, где можно таскать камеру"""
        self.years_line_rect = rect
    def handle_event(self, event):
        # Проверяем, заданы ли границы. Если нет - разрешаем драг везде (для отладки)
        has_bounds = self.years_line_rect is not None

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # ЛКМ
                # Начинаем тащить ТОЛЬКО если мышь внутри прямоугольника (или границ нет)
                if not has_bounds or self.years_line_rect.collidepoint(event.pos):
                    self.is_dragging = True
                    self.last_mouse_x = event.pos[0]
                else:
                    self.is_dragging = False
                    
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.is_dragging = False
                
        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging:
                current_mouse_x = event.pos[0]
                dx = current_mouse_x - self.last_mouse_x
                
                # МГНОВЕННОЕ перемещение
                self.offset_x += dx
                self.target_offset_x += dx
                
                self.last_mouse_x = current_mouse_x

    def focus_on(self, target_world_x):
        """
        Устанавливает камеру так, чтобы target_world_x оказался на позиции 80% экрана справа.
        Формула: TargetOffset = DesiredScreenPosition - TargetWorldPosition
        """
        # Желаемая позиция на экране (80% от ширины экрана)
        desired_screen_pos = self.gamedata.screen_x * 0.75
        
        # Вычисляем необходимое смещение камеры
        self.target_offset_x = desired_screen_pos - target_world_x
    def update(self):
        # Вычисляем разницу между тем, где мы есть, и тем, где хотим быть
        dx = self.target_offset_x - self.offset_x
        
        # Если разница ничтожна, просто фиксируем позицию (чтобы не дрожало)
        if abs(dx) < 0.5:
            self.offset_x = self.target_offset_x
            return

        # Формула плавного движения:
        # Прибавляем к текущей позиции часть расстояния (dx), умноженную на скорость и время кадра
        move_step = dx * self.speed * self.gamedata.dtmt
        
        self.offset_x += move_step
        
        # Защита от "перелета" цели из-за большого шага при низком FPS
        # Если шаг больше чем расстояние, просто ставим в цель
        if abs(move_step * 2) > abs(dx):
            self.offset_x = self.target_offset_x


class Years_Line:
    def __init__(self, gamedata, player,):
        self.player = player
        self.gamedata = gamedata
        self.camera = Camera(self.gamedata)
        self.visible_slots = []

        self.year_textures = {} # Кэш: {year_number: video.Texture}
        self.font = self.gamedata.font4
        self.current_year = 0 #так как делаем надпиьс сразу будет 1
        
        self.slots = []  # Заполненные слоты (история)

        self.history = {}

        self.last_slot_index = 0
        self.new_slot_x = int (self.gamedata.screen_x * 0.15)
        self.x_plus = int (self.gamedata.basic_card_width * 1.2)


        self.active_slot = None # Тот самый единственный слот справа для текущего действия
        
        self.card_w = self.gamedata.basic_card_width
        self.card_h = self.gamedata.basic_card_height
        self.spacing = 20 
        self.y = int(self.gamedata.screen_y * 0.5)
        self.x = int (self.gamedata.screen_x * 0.05)
        self.width = int (self.gamedata.screen_x * 0.9)
        self.height = (self.gamedata.screen_y * 0.24)

        scroll_area_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # Передаем этот прямоугольник в камеру
        self.camera.set_bounds(scroll_area_rect)

        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Основной фон
        bg_color = (55, 55, 55, 255)
        surf.fill(bg_color)
        
        # 2. РИСУЕМ ФОНОВУЮ СТРЕЛКУ (как на image_20.png)
        # Цвет чуть темнее основного
        arrow_bg_color = (50, 50, 50, 255) 
        
        # --- Вычисляем координаты по ТРЕБУЕМЫМ ПРОПОРЦИЯМ ---
        # Ты просил: 95% ширины по X, 80% высоты макс.
        max_arrow_width = self.width * 0.95
        
        # Расстояние от левого края канваса
        left_margin = (self.width - max_arrow_width) // 2 
        # Левая граница тела стрелки
        left = left_margin 
        # Правая граница ВСЕЙ стрелки (острие)
        right = left_margin + max_arrow_width 

        # Высота тела стрелки (пропорционально)
        # На image_20.png острие намного выше тела.
        # Давай сделаем тело стрелки, например, 40% высоты канваса,
        # а острие выйдет до 80%.
        
        body_h = self.height * 0.4
        head_h_max = self.height * 0.8
        
        body_top = (self.height - body_h) // 2
        body_bottom = (self.height + body_h) // 2
        mid_y = self.height // 2
        
        # Высота наконечника (выходит за пределы тела по Y)
        head_top = (self.height - head_h_max) // 2
        head_bottom = (self.height + head_h_max) // 2

        # Длина наконечника по X. Давай сделаем его, например, 15% ширины
        arrow_head_length = max_arrow_width * 0.15
        
        # Точка, где тело стрелки заканчивается и начинается наконечник по X
        arrow_neck_x = right - arrow_head_length
        
        # --- Координаты точек (как на image_20.png) ---
        points = [
            # 1. Левый верхний угол тела
            (left, body_top),
            
            # 2. Место привязки наконечника сверху-слева
            (arrow_neck_x, body_top),
            
            # 3. Левая-верхняя КРАЙНЯЯ точка наконечника (выходит за пределы!)
            (arrow_neck_x, head_top),
            
            # 4. ОСТРИЕ (самая правая точка, mid Y)
            (right, mid_y),
            
            # 5. Левая-нижняя КРАЙНЯЯ точка наконечника
            (arrow_neck_x, head_bottom),
            
            # 6. Место привязки наконечника снизу-слева
            (arrow_neck_x, body_bottom),
            
            # 7. Левый нижний угол тела
            (left, body_bottom)
        ]
        
        pygame.draw.polygon(surf, arrow_bg_color, points)

        # 3. Создаем финальную текстуру из Surface
        self.target_texture = video.Texture.from_surface(
            self.gamedata.renderer, 
            surf
        )
        
        # Создаем первый активный слот сразу
        self._create_new_active_slot()
        self.start_new_turn () 
    def check_recent_cards(self, card_name, turns_back=3):
        """
        Проверяет, была ли сыграна карта с именем card_name 
        за последние turns_back лет (включая текущий).
        """
        current_year = self.gamedata.game.y_line.current_year
        
        for i in range(turns_back):
            year_to_check = current_year - i
            if year_to_check < 1:
                continue
            
            # Получаем список слотов за этот год из истории
            slots = self.gamedata.game.y_line.history.get(year_to_check, [])
            
            for slot in slots:
                if slot.current_card and slot.current_card.card_data.name == card_name:
                    return True
        return False
    def get_year_texture(self, year):
        if year not in self.year_textures:
            surf = self.font.render(f"{self.gamedata.chosen_language['год']}: {year}", True, (200, 200, 200))
            self.year_textures[year] = video.Texture.from_surface(self.gamedata.renderer, surf)
        return self.year_textures[year]
    def start_new_turn (self):
        self.current_year += 1
        if self.current_year not in self.history:
            self.history[self.current_year] = []
        # Когда ход начался, текущий active_slot помечаем как начало нового года
        if self.active_slot:
            self.active_slot.year_label = self.current_year

        
        self.active_slot.line_x += self.x_plus //3
        
        self.new_slot_x += self.x_plus //3
            



    
    def _create_new_active_slot(self):
        """Создает новый активный слот справа от последнего заполненного"""
        index = len(self.slots) # Индекс нового слота равен кол-ву уже заполненных


        
        
        self.active_slot = Slot(
            self.gamedata, 
            self, 
            self.player, 
            index=index, 
            x=self.new_slot_x, 
            y=self.y + (self.height - self.card_h) // 2,
            year=self,
            is_active=True, # Флаг, что это активный слот

        )

        

        self.slots.append(self.active_slot)
        self.last_slot_index +=1
        self.new_slot_x += self.x_plus
        # Камера должна автоматически скроллить к новому слоту
        self.camera.focus_on(self.active_slot.line_x)
    def return_all_current_year_slots(self):
        """Возвращает список всех слотов текущего года"""
        return self.history.get(self.current_year, [])

    def return_all_last_year_slots(self):
        """Возвращает список всех слотов предыдущего года"""
        return self.history.get(self.current_year - 1, [])
    def how_many_times_played_this_turn(self, card_name):
        """Сколько раз конкретная карта разыграна в ТЕКУЩЕМ году"""
        count = 0
        for slot in self.history.get(self.current_year, []):
            if slot.current_card and slot.current_card.card_data.name == card_name:
                count += 1

        return count

    def get_played_card_names_this_turn(self):
        """Список имён карт, разыгранных в текущем году, ПО ПОРЯДКУ"""
        names = []
        for slot in self.history.get(self.current_year, []):
            if slot.current_card and slot.current_card.card_data.name:
                names.append(slot.current_card.card_data.name)
        return names
    

    def how_many_times_played_last_turn(self, card_name):
        """Сколько раз конкретная карта разыграна в ПРОШЛОМ году"""
        count = 0
        for slot in self.history.get(self.current_year - 1, []):
            if slot.current_card and slot.current_card.card_data.name == card_name:
                count += 1
        return count

    def get_played_card_names_last_turn(self):
        """Список имён карт, разыгранных в прошлом году, ПО ПОРЯДКУ"""
        names = []
        for slot in self.history.get(self.current_year - 1, []):
            if slot.current_card and slot.current_card.card_data.name:
                names.append(slot.current_card.card_data.name)
        return names

    def was_card_played_this_turn(self, card_name, exclude_self=False):
        """Была ли карта разыграна в текущем году"""
        count = self.how_many_times_played_this_turn(card_name)
        if exclude_self:
            return count > 1
        return count > 0

    def was_card_played_last_turn(self, card_name):
        """Была ли карта разыграна хотя бы раз в прошлом году"""
        return self.how_many_times_played_last_turn(card_name) > 0
    def get_total_cards_played_this_turn_no_tokens(self):
        """Сколько карт разыграно в текущем году, НЕ считая токены"""
        return len([s for s in self.history.get(self.current_year, []) 
                    if not s.current_card or 'токен' not in s.current_card.card_data.tags])

    def get_total_cards_played_this_turn(self):
        """Сколько всего карт разыграно в текущем году"""
        return len(self.history.get(self.current_year, []))

    def commit_action(self, card_instance):
        """
        Вызывается игроком, когда он разыграл карту в активный слот.
        1. Привязывает карту к текущему активному слоту.
        2. Превращает активный слот в обычный (исторический).
        3. Создает НОВЫЙ активный слот справа.
        """
        if not self.active_slot:
            return False
            
        # 1. Размещаем карту
        self.active_slot.place_card(card_instance)
        self.active_slot.is_active = False # Больше не активен
        
        # 2. Перемещаем в список истории
        
        
        # 3. Создаем следующий активный слот
        self._create_new_active_slot()
        
        return True

    def get_active_slot(self):
        return self.active_slot

    def draw(self):
            self.visible_slots = []
            renderer = self.gamedata.renderer
            old_viewport = renderer.get_viewport()
            
            # 1. Рисуем подложку (в глобальных координатах, до вьюпорта)
            self.target_texture.draw(dstrect=(self.x, self.y, self.width, self.height))
            
            # 2. Включаем вьюпорт (теперь 0,0 — это левый верхний угол нашей линии)
            renderer.set_viewport((self.x, self.y, self.width, self.height))
            
            # 3. Считаем оффсет так, чтобы первый слот (с x=new_slot_x) 
            # рисовался правильно относительно начала вьюпорта.
            # Вычитаем self.x, потому что вьюпорт уже "сдвинул" экран на это расстояние.
            draw_offset = self.camera.offset_x - self.x
            
            for slot in self.slots:
                # Теперь метод draw_inside_viewport будет возвращать True, если он виден
                if slot.draw_inside_viewport(draw_offset, 0, self.width):
                    self.visible_slots.append(slot)

            # 4. ОБЯЗАТЕЛЬНО возвращаем как было
            renderer.set_viewport(old_viewport)

            arrow_tex = self.gamedata.текстуры['additional'].get('arrow')
        
            if self.active_slot and arrow_tex:
                t = pygame.time.get_ticks() / 1000  # Переводим в секунды
            
                # 2. Параметры прыжка
                amplitude = 10  # Прыгаем на 10 пикселей вверх-вниз
                speed = 5       # Скорость махов

                bobbing = math.sin(t * speed) * amplitude

                global_active_x = self.active_slot.line_x + self.camera.offset_x
                
                # Размеры стрелки (можно захардкодить или взять из текстуры)
                arrow_w = int(self.gamedata.screen_x * 0.02) 

                # Вычисляем высоту, сохраняя пропорции (aspect ratio)
                # Исходные: w=10, h=19. Значит h = w * (19/10)
                arrow_h = int(arrow_w * 1.9)
                
                # Считаем X, чтобы стрелка была ПО ЦЕНТРУ слота
                arrow_draw_x = global_active_x + (self.active_slot.width // 2) - (arrow_w // 2)
                
                # Считаем Y, чтобы стрелка была под слотом
                # Y линии + Высота линии + небольшой отступ

                base_y = self.y + self.height //1.1
                arrow_draw_y = base_y + bobbing
                
                # --- РИСУЕМ СТРЕЛКУ (ВВЕРХ) ---
                
                # pygame._sdl2.video.Texture.draw() принимает угол:
                # angle (float) -- The angle (in degrees) to rotate dstrect around (clockwise).
                
                arrow_tex.draw(
                    dstrect=(int(arrow_draw_x), int(arrow_draw_y), arrow_w, arrow_h),
                    angle=-90, # Поворачиваем на 90 градусов против часовой (смотрим вверх)
                    origin=None # Поворачиваем вокруг центра текстуры (по умолчанию)
                )
            else:
                raise ValueError ('asaadsasdasdasdasd')
            

        



class Slot:
    def __init__(self, gamedata, line, player, index, x, y, year, is_active=False, year_label=None):
        self.gamedata = gamedata
        self.line_x = x #какой x ОТНОСИТЕЛЬНО ЛИНИИ поэтому может быть огромным там 3000 если уже много слотов и т.д.
        self.y = y
        self.line = line
        self.player = player
        self.index = index
        self.current_card = None
        self.year_label = year_label
        self.is_active = is_active # Важно!
        self.year = year
        
        self.width = self.gamedata.basic_card_width
        self.height = self.gamedata.basic_card_height
        
        # Разные текстуры для активного и обычного слота
        self.get_texture ()
    

    def draw_inside_viewport(self, offset_x, limit_left, limit_right):
        # real_x теперь считается относительно нуля вьюпорта
        real_x = self.line_x + offset_x
        
        # Простая проверка: если слот целиком вне вьюпорта (0...width), не тратим ресурсы
        if (real_x + self.width) < limit_left or real_x > limit_right:
            return False
        
        if self.year_label:
            tex = self.line.get_year_texture(self.year_label)
            # Рисуем чуть выше карты (y=0 или около того)
            # Текст будет идеально скроллиться вместе со слотом
            tex.draw(dstrect=(int(real_x), 5, tex.width, tex.height))


        draw_y = (self.line.height - self.height) // 2
        
        # РИСУЕМ (координаты 0...width, 0...height)
        self.texture.draw(dstrect=(int(real_x), int(draw_y), self.width, self.height))
        
        if self.current_card:
            # У карты тоже должны быть координаты внутри вьюпорта
            self.current_card.x = real_x
            self.current_card.y = draw_y
            self.current_card.visual_link_to_slot = False
            self.current_card.draw() # Карта сама должна уметь рисоваться по своим x,y
        return True

          




    def get_texture (self):
            self.texture = self.gamedata.текстуры["additional"].get("hollow_slot")

    def draw_with_offset(self, offset_x, offset_y):
        draw_x = self.x + offset_x
        draw_y = self.y + offset_y

        if draw_x + self.width < 0 or draw_x > self.gamedata.screen_x:
            return
    

        # Отрисовка рамки
        if self.texture:
            self.texture.draw(dstrect=(int(draw_x), int(draw_y), self.width, self.height))

            

        # Отрисовка карты внутри
        if self.current_card:
            self.current_card.draw()

    def place_card(self, card):
        self.line.history[self.line.current_year].append(self)
        self.current_card = card
        card.hand_slot = self # Визуально привязана к слоту



class HandSlot:
    def __init__(self, index, player, x, y, hand):
        self.index = index
        self.current_card = None
        self.player = player
        self.x = x
        self.y = y
        self.width = self.player.gamedata.basic_card_width
        self.height = self.player.gamedata.basic_card_height
        self.hand = hand

    def draw(self):

        if self.current_card:
            self.current_card.draw()
    

    def is_empty(self):
        return self.current_card is None

    def add_card(self, card):
        self.current_card = card
        card.hand_slot = self

    #  if card.visible == False:
    #  card.x = self.x
    #     card.y = self.y
    #     card.visible = True
    def is_clicked(self, mouse_pos, use_sound=True):
        if (
            self.x <= mouse_pos[0] <= self.x + self.width
            and self.y <= mouse_pos[1] <= self.y + self.height
        ):
            #  if use_sound:
            # self.gamedata.play_sound ('button') ЫЫЫЫЫЫЫЫЫЫ

            return True
        else:
            return False

    def is_under_cursor(self, mouse_pos):
        return (
            self.x < mouse_pos[0] < self.x + self.width
            and self.y < mouse_pos[1] < self.y + self.height
        )

    def remove_card(self):
        self.hand.remove_card(self.current_card)


class Hand:
    def __init__(self, player, gamedata):
        self.player = player
        self.gamedata = gamedata
        self.max_capacity = 7

        card_w = self.gamedata.basic_card_width
        hand_spacing = 10
        hand_total_w = (card_w + hand_spacing) * self.max_capacity
        hand_start_x =  self.gamedata.screen_x * 0.35

        # Рука всегда снизу, так как игрок один
        hand_y = self.gamedata.screen_y * 0.8

        self.slots = []
        for i in range(self.max_capacity):
            sx = hand_start_x + (i-1) * (card_w // 2 + hand_spacing)
            self.slots.append(HandSlot(i, player, sx, hand_y, self))

    def add_card(self, card_instance):
        """Добавляет карту в первый свободный слот руки"""
        for slot in self.slots:
            if slot.is_empty():
                slot.add_card(card_instance)
                return slot
        return False

    def remove_card(self, card_instance):
        """Удаляет карту и схлопывает очередь"""
        found = False
        for slot in self.slots:
            if slot.current_card == card_instance:
                slot.current_card = None  # Очищаем слот
                found = True
                break

        if found:
            self.reorganize_hand()  # Тот самый сдвиг
            return True
        return False

    def reorganize_hand(self):
        """Сдвигает все карты максимально влево, не удаляя сами слоты"""
        # 1. Извлекаем все живые карты из слотов
        existing_cards = [
            s.current_card for s in self.slots if s.current_card is not None
        ]

        # 2. Очищаем абсолютно все слоты
        for slot in self.slots:
            slot.current_card = None

        # 3. Заполняем слоты заново по порядку
        for i, card in enumerate(existing_cards):
            self.slots[i].add_card(card)

    def get_cards(self):
        """Возвращает список всех существующих карт в руке (без пустых слотов)"""
        return [s.current_card for s in self.slots if not s.is_empty()]
