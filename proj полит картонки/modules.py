
from gamedata import *
from cards_systems import *

class ActionPointsManipulator:
    def __init__(self, player, gamedata):
        self.gamedata = gamedata
        self.player = player
        
        # НАСТРОЙКИ БАЛАНСА
        self.max_actions = 4       # Сколько очков дается в начале года
        self.current_actions = 4   # Текущее количество очков

        self._cache_val = None
        self.curr_tex = None
        self.max_tex = None
        self.label_tex = None

    def restore_per_turn(self):
        """
        Вызывается в начале каждого года.
        Сбрасывает очки до максимума. Накопления нет (сгорает всё, что не потратили).
        """
        self.current_actions = self.max_actions

    def spend(self, amount):
        """
        Потратить очки действия. 
        Возвращает True если успешно, False если не хватает очков.
        """
        if amount > self.current_actions:
            return False  # Недостаточно очков действий
        self.current_actions -= amount
        return True  # Успешно потратили

    def can_afford(self, amount):
        """Проверка: хватит ли очков?"""
        return self.current_actions >= amount

    def get_remaining(self):
        """Возвращает текущее кол-во очков для отображения в UI"""
        return self.current_actions
    def _update_textures(self):
        """Обновляем текстуры только при изменении значений"""
        renderer = self.gamedata.renderer
        font = self.gamedata.font4
        
        # Основные цифры
        curr_surf = font.render(str(self.current_actions), True, (220, 220, 220))
        max_surf = font.render(str(self.max_actions), True, (150, 150, 150))
        self.curr_tex = video.Texture.from_surface(renderer, curr_surf)
        self.max_tex = video.Texture.from_surface(renderer, max_surf)
        
        # Надпись (делаем один раз или при смене языка)
        if not self.label_tex:
            label_text = self.gamedata.chosen_language['actions_points']
            label_surf = self.gamedata.font3.render(label_text, True, (180, 180, 180))
            self.label_tex = video.Texture.from_surface(renderer, label_surf)
        
        self._cache_val = self.current_actions
    def draw(self):
        # Если значение изменилось — пересоздаем текстуры
        if self._cache_val != self.current_actions or not self.curr_tex:
            self._update_textures()

        renderer = self.gamedata.renderer
        w = int(self.gamedata.screen_x * 0.06)
        h = int(self.gamedata.screen_y * 0.06)
        x = int(self.gamedata.screen_x * 0.825) - (w // 2)
        y = int(self.gamedata.screen_y * 0.87) - (h // 2)

        # Фон
        renderer.draw_color = (30, 30, 30, 255)
        renderer.fill_rect((x, y, w, h))

        mid_x = x + (w // 2)
        line_margin = 8

        # Разделитель
        renderer.draw_color = (255, 255, 255, 255)
        renderer.draw_line((mid_x, y + line_margin), (mid_x, y + h - line_margin))

        # Отрисовка из кэша
        self.curr_tex.draw(dstrect=(mid_x - self.curr_tex.width - 10, y + (h - self.curr_tex.height) // 2))
        self.max_tex.draw(dstrect=(mid_x + 10, y + (h - self.max_tex.height) // 2))
        self.label_tex.draw(dstrect=(x + (w - self.label_tex.width) // 2, y + h + 5))

class InfluenceManager:
    def __init__(self, gamedata, target_influence=10):
        self.gamedata = gamedata
        self.current_influence = 0
        self.target_influence = target_influence # Сколько нужно для победы в раунде

        self._cache_val = None
        self.curr_tex = None
        self.max_tex = None
        self.label_tex = None

    def add_end_of_turn_bonus(self):
        """Вызывается автоматически в конце каждого хода (+1 за выживание)"""
        self.current_influence += 1

    def reward_action(self, amount):
        """Вызывается при успешном/удачном розыгрыше карт"""
        self.current_influence += amount

    def check_win(self):
        """Проверка: набрали ли мы достаточно влияния для следующего наследника?"""
        return self.current_influence >= self.target_influence

    def get_progress_percent(self):
        """Для UI: возвращает процент выполнения цели (0.0 - 1.0)"""
        return min(self.current_influence / self.target_influence, 1.0)

    def reset_for_new_heir(self, difficulty_multiplier=1.2):
        """
        Вызывается, когда вступает в силу новый наследник.
        Сбрасывает очки и повышает планку для следующего раунда.
        """
        self.current_influence = 0
        self.target_influence = int(self.target_influence * difficulty_multiplier)
    def _update_textures(self):
        renderer = self.gamedata.renderer
        font = self.gamedata.font4
        
        curr_surf = font.render(str(self.current_influence), True, (220, 220, 220))
        target_surf = font.render(str(self.target_influence), True, (150, 150, 150))
        self.curr_tex = video.Texture.from_surface(renderer, curr_surf)
        self.target_tex = video.Texture.from_surface(renderer, target_surf)
        
        if not self.label_tex:
            label_text = self.gamedata.chosen_language['influence']
            label_surf = self.gamedata.font7.render(label_text, True, (180, 180, 180))
            self.label_tex = video.Texture.from_surface(renderer, label_surf)
            
        self._cache_val = self.current_influence
    def draw(self):
        renderer = self.gamedata.renderer

        # 1. Проверяем кэш. Если данные изменились — обновляем текстуры ОДИН раз
        if self._cache_val != self.current_influence or not self.curr_tex:
            self._update_textures()
        
        # 2. Позиционирование
        w = int(self.gamedata.screen_x * 0.06)
        h = int(self.gamedata.screen_y * 0.06)
        
        x = int(self.gamedata.screen_x * 0.16) - (w // 2)
        y = int(self.gamedata.screen_y * 0.87) - (h // 2)
        
        # 3. Фон плашки
        renderer.draw_color = (30, 30, 30, 255)
        renderer.fill_rect((x, y, w, h))
        
        # 4. Отрисовка элементов
        mid_x = x + (w // 2)
        line_margin = 8
        
        # Вертикальный разделитель
        renderer.draw_color = (255, 255, 255, 255)
        renderer.draw_line((mid_x, y + line_margin), (mid_x, y + h - line_margin))
        
        # Отрисовка ГOTOВЫХ текстур (теперь берем их ширину/высоту напрямую из текстур)
        # Текущее влияние
        curr_x = mid_x - self.curr_tex.width - 10
        curr_y = y + (h - self.curr_tex.height) // 2
        self.curr_tex.draw(dstrect=(curr_x, curr_y, self.curr_tex.width, self.curr_tex.height))
        
        # Цель (максимум)
        target_x = mid_x + 10
        target_y = y + (h - self.target_tex.height) // 2
        self.target_tex.draw(dstrect=(target_x, target_y, self.target_tex.width, self.target_tex.height))
        
        # Подпись под плашкой
        label_x = x + (w - self.label_tex.width) // 2
        label_y = y + h + 5
        self.label_tex.draw(dstrect=(label_x, label_y, self.label_tex.width, self.label_tex.height))
class GamePointsManipulator:
    def __init__(self, gamedata, player):
        self.player = player
        self.gamedata = gamedata
        
        # Начальные значения (пусть будет по 50 из 100 для баланса)
        self.points = {

            'армия': 100,

            'поддержка народа': 100,

            'поддержка элит': 100,

            'деньги': 100,

        }

        self.anim_speed = 0.04

        self.flash_timers = {k: 0.0 for k in self.points}
        # Цвет вспышки (красный или зеленый)
        self.flash_colors = {k: (255, 255, 255) for k in self.points}

        self.anim_points = self.points.copy ()
        self.min_val = 0
        self.max_val = 200

    def change_stat(self, stat_name, amount):
        if stat_name not in self.points:
            return

        # Меняем значение
        self.points[stat_name] += amount

        # Зажимаем в границы (кроме денег, их может быть много)
        if stat_name != 'деньги':
            self.points[stat_name] = max(self.min_val, min(self.max_val, self.points[stat_name]))

        self.flash_timers[stat_name] = 1.0 # 100% яркости
        if amount > 0:
            self.flash_colors[stat_name] = (100, 255, 100) # Зеленоватый
        else:
            self.flash_colors[stat_name] = (255, 100, 100) # Красноватый

        # Проверка на "ГГ ВП" (если стата упала в 0)
        if self.points[stat_name] <= self.min_val:
            self.trigger_game_over(stat_name)
    def apply_effects(self, effects_dict):
        """
        Массовое изменение параметров (новый способ).
        Принимает словарь: {'армия': 10, 'деньги': -5}
        """
        if not effects_dict:
            return

        for stat, value in effects_dict.items():
            self.change_stat(stat, value)

    def trigger_game_over(self, cause):
        print(f"ПОРАЖЕНИЕ! Причина: {cause} на нуле.")
        # Тут вызываем метод gamedata для смены экрана на экран смерти
    def get_texture (self, name):
            """Получает иконку: берет текстуры, ищет в 'icons', находит f'{name}_icon'"""
            icon_key = f"{name}_icon"
            
            # Проверка, чтобы не упасть, если иконки вдруг нет
            if name in self.points and icon_key in self.gamedata.текстуры.get('icons', {}):
                return self.gamedata.текстуры['icons'][icon_key]
            
            # Возвращаем None или иконку-заглушку, если текстуры нет
            return None
    def update(self, dt):
        """
        dt — время в секундах (например, 0.016 для 60 FPS).
        Вызывай этот метод в главном цикле игры.
        """
        for key in self.points:
            target = self.points[key]
            current = self.anim_points[key]
            
            # Если значения почти равны, приравниваем их (чтобы не дрожали)
            if abs(target - current) < 0.1:
                self.anim_points[key] = target
            else:
                # Математика "плавного догона" (Lerp-подобная)
                # Изменение пропорционально разнице: чем дальше цель, тем быстрее летим
                diff = target - current
                self.anim_points[key] += diff * self.anim_speed * dt

            if self.flash_timers[key] > 0:
                self.flash_timers[key] -= dt * 0.02 # За 0.33 сек вспышка исчезнет
                if self.flash_timers[key] < 0:
                    self.flash_timers[key] = 0

    def draw(self):
        renderer = self.gamedata.renderer
        
        # Начальные координаты HUD
        hud_x = int(self.gamedata.screen_x * 0.02)
        start_y = int(self.gamedata.screen_y * 0.05)
        
        icon_size = self.gamedata.screen_x * 0.03
        bar_height = self.gamedata.screen_y * 0.03
        bar_width_max = self.gamedata.screen_x * 0.2
        spacing_h = self.gamedata.screen_y * 0.015
        spacing_v = self.gamedata.screen_x * 0.03
        
        # ==========================================
        # 1. РАСЧЕТ И ОТРИСОВКА ПОДЛОЖКИ
        # ==========================================
        num_items = len(self.anim_points)
        
        # Общая высота всех элементов (учитываем, что после последнего элемента отступ не нужен)
        total_height = num_items * icon_size + (num_items - 1) * spacing_v


        # Общая ширина самого длинного ряда (иконка + пробел + полоска)
        row_width = icon_size + spacing_h + bar_width_max
        
        # Координаты и размеры подложки (отступы -5 и +5 дают +10 к размерам)
        bg_x = hud_x - 5
        bg_y = start_y - 5
        bg_w = row_width + 10
        bg_h = total_height + 10
        
        # Рисуем подложку
        renderer.draw_color = (55, 55, 55, 255)
        renderer.fill_rect((bg_x, bg_y, bg_w, bg_h))
        # ==========================================

        # Возвращаем start_y в переменную цикла, чтобы она менялась
        current_draw_y = start_y
        
        for name, value in self.anim_points.items():
            # 1. Иконка
            icon_tex = self.get_texture(name)
            if icon_tex:
                icon_tex.draw(dstrect=(hud_x, current_draw_y, icon_size, icon_size))
            
            # Позиция полоски
            bar_x = hud_x + icon_size + spacing_h
            bar_y = current_draw_y + (icon_size - bar_height) // 2
            
            # --- ОПРЕДЕЛЯЕМ ПРЯМОУГОЛЬНИКИ ---
            # Вся рамка (черная)
            frame_rect = (bar_x, bar_y, bar_width_max, bar_height)
            # Внутренняя часть (серая подложка)
            inner_rect = (bar_x + 2, bar_y + 2, bar_width_max - 4, bar_height - 4)
            
            # --- РИСУЕМ ---
            # 1. Рамка
            renderer.draw_color = (30, 30, 30, 255)
           # renderer.fill_rect(frame_rect)
            
            # 2. Подложка (серая)
            renderer.draw_color = (100, 100, 100, 255)
            renderer.fill_rect(inner_rect)
            
            # 3. Сама полоска (прогресс)

            


            fill_w = self.calculate_fill_width(name, value, bar_width_max - 4)
            # Прямоугольник заполнения (используем тот же Y и X, что у inner_rect)
            progress_rect = (bar_x + 2, bar_y + 2, fill_w, bar_height - 4)

            t = self.flash_timers[name]
            base_col = self.flash_colors[name]
            r = int(171 - (171 - base_col[0]) * t)
            g = int(171 - (171 - base_col[1]) * t)
            b = int(171 - (171 - base_col[2]) * t)
            
            # Цвет
            if t > 0.05:
                renderer.draw_color = (r, g, b, 255)
            else:
                renderer.draw_color = self.get_bar_color(name, value)
            renderer.fill_rect(progress_rect)
            
            current_draw_y += icon_size + spacing_v

    def calculate_fill_width(self, name, value, max_w):
        if name == 'деньги':
            threshold = 100.0  # Точка перелома (50% бара)
            half_w = max_w / 2
            
            if value <= threshold:
                # Линейная часть: от 0 до 100 денег занимают от 0 до 50% ширины
                pct = max(0, value) / threshold
                return int(half_w * pct)
            else:
                # Логарифмическая часть: после 100 денег
                # Считаем, сколько "логарифмических" шагов от 100 до 10000 (или любого максимума)
                # log10(100) = 2, log10(10000) = 4. Разница = 2.
                log_min = math.log10(threshold)
                log_max = math.log10(10000) # Твой предел, при котором бар заполнится на 100%
                
                val_log = math.log10(value)
                
                # Находим прогресс внутри логарифмического отрезка (от 0.0 до 1.0)
                log_pct = (val_log - log_min) / (log_max - log_min)
                log_pct = min(1.0, max(0.0, log_pct)) # Ограничиваем
                
                # Итоговая ширина = Половина (за 100 монет) + Процент от оставшейся половины
                return int(half_w + (half_w * log_pct))
                
        else:
            # Для остальных стат оставляем старую линейную логику
            return int(max_w * (value / self.max_val))

    def get_bar_color(self, name, value):
      #  if name == 'деньги': return (255, 215, 0, 255) # Золотой для денег
      #  if value < 50: return (200, 50, 50, 255) # Красный (критично)
      #  if value > 150: return (50, 200, 50, 255) # Зеленый (отлично)
        return (171, 171, 171, 255) # Обычный серый

class OnTurnStartLogic:
    def __init__(self, gamedata, game_calculators):
        self.gamedata = gamedata
        self.calculators = game_calculators
        self.calculators.start_turn_logic = self

    def process_turn_start(self, player):
        # Пока тут только обновление стоимости, но можно добавлять любую логику старта
        self.calculators.update_cost_for_player()
        self.process_auras(player, 'on_turn_start') # Фильтр по подтипу

    def process_auras(self, player, target_subtype):
        player_data = self.calculators.player_data

        # 1. Обрабатываем ауры на ИГРОКЕ
        i = 0
        player_auras = player_data["player_auras"]
        while i < len(player_auras):
            effect = player_auras[i]
            
            # Проверяем подтип (начало хода?)
            if effect.aura_subtype == target_subtype:

                effect.trigger_aura(player)
                
                # Уменьшаем ходы, если эффект временный

                if effect.typee in ["turns_only", "instances_for_turns"]:
                    effect.instances -= 1
                    if effect.instances <= 0:
                        player_auras.pop(i)
                        continue
            
            i += 1

        # 2. Обрабатываем ауры МИНЬОНОВ
        # Тут лучше итерировать по списку minion_auras, чтобы не бегать по слотам
        i = 0
        minion_auras = player_data["minion_auras"]
        while i < len(minion_auras):
            effect = minion_auras[i]
            
            # ВАЖНО: Проверяем, жива ли карта-источник
            # (Если карты нет в слоте, или слот пуст — удаляем ауру)
            # Предполагаем, что self.card — это источник
            if not effect.card or not effect.card.hand_slot or not effect.card.hand_slot.current_card:
                 minion_auras.pop(i)
                 continue

            if effect.aura_subtype == target_subtype:
               
                    effect.trigger_tick(player)
            
            i += 1

class OnTurnEndLogic:
    def __init__(self, gamedata, game_calculators):
        self.gamedata = gamedata
        self.calculators = game_calculators
        # Создаем обратную ссылку в основном классе
        self.calculators.end_turn_logic = self

    def trigger_effects_end_turn(self, player):
        """Уменьшает turns для эффектов призыва и розыгрыша"""
        # Доступ к данным через self.calculators

        
        for list_key in ["on_card_play_effects", "on_summon_effects"]:
            effects_list = self.calculators.player_data[list_key]
            i = 0
            while i < len(effects_list):

                effect = effects_list[i]
                if effect.typee in ["turns_only", "instances_for_turns"]:
                    effect.turns -= 1
                    if effect.turns <= 0:
                        effects_list.pop(i)
                        continue
                i += 1

    def trigger_on_end_turn_cost_changers(self, player):
        """
        Обрабатывает cost changers в конце хода игрока.
        Уменьшает turns для типов 'turns_only' и 'instances_for_turns'
        """
        # Получаем прямой доступ к данным единственного игрока
        player_data = self.calculators.player_data
        
        changer_flag = False
        i = 0
        # Доступ к списку изменителей без индекса игрока
        cost_changers = player_data["cost_changers"]

        while i < len(cost_changers):
            changer = cost_changers[i]

            # Обрабатываем только те типы, которые реагируют на конец хода
            if changer.typee in ["turns_only", "instances_for_turns"]:
                changer.turns -= 1

                if changer.turns == 0:
                    # Убираем эффект из стоимости
                    # Проверяем наличие тега в текущих изменениях
                    if changer.tag in player_data["tags_cost_change_current"]:
                        player_data["tags_cost_change_current"][changer.tag] -= changer.cost_change

                    # Удаляем чейнджер из списка
                    cost_changers.pop(i)
                    changer_flag = True
                    # НЕ УВЕЛИЧИВАЕМ i, так как следующий элемент сдвинулся на текущую позицию
                else:
                    i += 1  # Переходим к следующему
            else:
                i += 1  # Переходим к следующему

        if changer_flag:
            # Вызов метода основного класса через ссылку для пересчета стоимостей
            self.calculators.update_cost_for_player()

    def process_turn_end(self, player):

        self.trigger_on_end_turn_cost_changers(player)
        
        self.trigger_effects_end_turn(player)

        self.process_auras(player, 'at turn end')


    def process_auras(self, player, target_subtype):
        player_data = self.calculators.player_data

        # 1. Обрабатываем ауры на ИГРОКЕ
        i = 0
        player_auras = player_data["player_auras"]

        while i < len(player_auras):

            effect = player_auras[i]
            
            # Проверяем подтип (начало хода?)
            if effect.aura_subtype == target_subtype:

                effect.trigger_aura(player)
                
                # Уменьшаем ходы, если эффект временный
                if effect.typee in ["turns_only", "instances_for_turns"]:

                    effect.instances -= 1
                    if effect.instances <= 0:
                        player_auras.pop(i)
                        continue
            
            i += 1

        # 2. Обрабатываем ауры МИНЬОНОВ
        # Тут лучше итерировать по списку minion_auras, чтобы не бегать по слотам
        i = 0
        minion_auras = player_data["minion_auras"]
        while i < len(minion_auras):
            effect = minion_auras[i]
            
            # ВАЖНО: Проверяем, жива ли карта-источник
            # (Если карты нет в слоте, или слот пуст — удаляем ауру)
            # Предполагаем, что self.card — это источник
            if not effect.card or not effect.card.hand_slot or not effect.card.hand_slot.current_card:
                 minion_auras.pop(i)
                 continue

            if effect.aura_subtype == target_subtype:
                effect.trigger_aura(player)
            
            i += 1
        self.calculators.update_aura_buttons()

class OnCardPlayLogic:
    def __init__(self, gamedata, game_calculators):
        self.gamedata = gamedata
        self.calculators = game_calculators
        self.calculators.card_play_logic = self

    def process_card_play(self, card, player):
        # Сначала обрабатываем изменители стоимости
        self.trigger_cost_changers(card, player)
        
        # Затем активируем эффекты "при розыгрыше"
        effects = self.calculators.player_data["on_card_play_effects"]
        i = 0
        while i < len(effects):
            eff = effects[i]
            result = eff.trigger_play_effect(card, player)
            if result:
                if eff.typee in ["instances_for_turns", "instances_only"]:
                    eff.instances -= 1
                    if eff.instances <= 0:
                        effects.pop(i)
                        continue
            i += 1
            
        # В конце вызываем триггеры призыва (раз карта вышла на поле)
        self.calculators.trigger_on_summon_effects(card, player)

    def trigger_cost_changers(self, card, player):
        """Обработка чейнджеров стоимости при розыгрыше"""
        # Получаем прямой доступ к данным единственного игрока
        player_data = self.calculators.player_data
        
        changer_flag = False
        i = 0
        # Доступ к списку изменителей без индекса игрока
        cost_changers = player_data["cost_changers"]

        while i < len(cost_changers):
            changer = cost_changers[i]
            
            # Если тег карты не совпадает с тегом чейнджера — пропускаем
            if changer.tag not in card.card_data.tags:
                i += 1
                continue
                
            if changer.typee in ["instances_for_turns", "instances_only"]:
                changer.instances -= 1
                
                if changer.instances == 0:
                    # Убираем эффект из стоимости
                    if changer.tag in player_data["tags_cost_change_current"]:
                        player_data["tags_cost_change_current"][changer.tag] -= changer.cost_change

                    # Удаляем чейнджер из списка
                    cost_changers.pop(i)
                    changer_flag = True
                    # НЕ увеличиваем i, так как следующий элемент сдвинулся на текущую позицию
                else:
                    i += 1
            else:
                i += 1

        if changer_flag:
            # Пересчитываем стоимость всех карт в руке
            self.calculators.update_cost_for_player()
            
        # Сбрасываем стоимость карты к базовой (на случай если баффы кончились прямо сейчас)
        card.card_data.cost = card.card_data.no_active_buffs_cost

class GameCalculators:
    def __init__(self, game, gamedata):
        self.game = game
        self.gamedata = gamedata
        self.gamedata.calculators = self

        self.player_data = {}  # Основная структура

        self.tags_cost_change_base = {}

        
        OnTurnEndLogic(self.gamedata, self)
        OnTurnStartLogic(self.gamedata, self)
        OnCardPlayLogic(self.gamedata, self)
    def add_aura (self, target = None, effect = None):

        if not target:
            raise NotImplementedError ('adasdadasd')

        if effect.aura_type == 'player':
              self.player_data['player_auras'].append(effect)
        self.update_aura_buttons()

    def update_aura_buttons(self):
        # Работаем только с единственным игроком (ключ 0 или просто напрямую)
        p_auras = len(self.player_data["player_auras"])
        m_auras = len(self.player_data["minion_auras"])
        total_auras = p_auras + m_auras
        
        # Передаем 0, так как у нас один игрок с номером 0
        self.game.update_aura_button(0, total_auras)



    def trigger_copy_card(self, card, player): #OLD
        slot = self.find_next_free_slot(player)
        if not slot:
            return False
        else:
            copy_data = copy.deepcopy(card.card_data)
            new_card = CardInstance(
                self.gamedata, player, name=copy_data.name, card_data=copy_data
            )
            result = self.gamedata.game.board.put_card_on_board(new_card)
            if result:
                new_card.hand_slot = result
                new_card.x = result.x
                new_card.y = result.y
                self.trigger_on_summon_effects(new_card, player)


    def trigger_on_summon_effects(self, card, player):
        tag_counts = self.player_data["summoned_tags_count"]

        # Итерируемся по тегам ПРИЗВАННОЙ карты
        for tag in card.card_data.tags:
            if tag in tag_counts:
                tag_counts[tag] += 1
            else:
                # На случай, если появился новый тег, которого нет в базе gamedata
                raise Exception(f"{tag} - нет такого тега в гамедата словаре")
        effects = self.player_data["on_summon_effects"]
        i = 0
        while i < len(effects):
            effect = effects[i]
            # Вызываем логику самого эффекта
            result = effect.trigger_summon_effect(card, player)

            if result:
                # Если эффект сработал, уменьшаем инстансы
                # Метод вернет True, если эффект был УДАЛЕН из списка
                is_removed = self._process_effect_instances(effect, player)

                if is_removed:
                    # Если удалили — индекс не увеличиваем, так как следующий элемент встал на это место
                    continue

            i += 1

    def find_next_free_slot(self, player): #OLD
        # Исправлено: обращаемся к board_slots переданного игрока
        for slot in player.board_slots:
            if slot.current_card is None:
                return slot
        return None

    def make_tags_lists(self):
        for name in self.gamedata.tags:
            self.tags_cost_change_base[name] = 0
        self.player_data["tags_cost_change_current"] = copy.deepcopy(self.tags_cost_change_base)

    def update_currents_tags(self):
        self.player_data["current_cost_change_active_tags"].clear()
        for classs in self.player_data["cost_changers"]:
            self.player_data["current_cost_change_active_tags"].add(classs.tag)

    def get_cost_changer_effect(self, player, classes_list):  # list list
        for classs in classes_list:
            self.player_data["tags_cost_change_current"][classs.tag] += classs.cost_change
            self.player_data["cost_changers"].append(classs)
        self.update_currents_tags()
        self.update_cost_for_player()

    def _process_effect_instances(self, effect, player):
        """Уменьшает заряды и удаляет эффект, если они кончились"""
        if effect.typee in ["instances_for_turns", "instances_only"]:
            effect.instances -= 1
            if effect.instances <= 0:
                for list_name in ["on_summon_effects", "on_card_play_effects"]:
                    target_list = self.player_data[list_name]
                    if effect in target_list:
                        target_list.remove(effect)
                        return True  # Эффект удален
        return False  # Эффект остался в списке

    def trigger_on_card_play(self, card, player):
        self.card_play_logic.process_card_play(card, player)

    def update_cost_for_player(self):
        # Только один игрок
        player = self.gamedata.player
        
        # 1. Сброс стоимости к базовой
        for slot in player.hand.slots:
            if slot.current_card:
                card_instance = slot.current_card
                card_instance.card_data.cost = card_instance.card_data.no_active_buffs_cost

        # 2. Применение модификаторов
        for tag in self.player_data["current_cost_change_active_tags"]:
            for slot in player.hand.slots:
                if slot.current_card:
                    card_instance = slot.current_card
                    if tag in card_instance.card_data.tags:
                        card_instance.card_data.cost += self.player_data["tags_cost_change_current"][tag]
                        card_instance.card_data.cost = max(0, card_instance.card_data.cost)

    def init_calculations_type(self):
        # Инициализируем данные только для одного игрока
        player = self.gamedata.player # Берем единственного игрока
        self.player_data = { # Используем жестко 0 или 
            "occupied_slots": 0,
            "cards_played_this_turn": 0,
            "overall_played_cards": 0,
            "total_elixir_spent": 0,
            "cards_drawn": 0,
            "combos_triggered": 0,
            "tags_cost_change_current": 0,
            "current_cost_change_active_tags": set(),
            "cost_changers": list(),
            "on_card_play_effects": [],
            "on_summon_effects": [],
            "summoned_tags_count": {tag: 0 for tag in self.gamedata.tags},
            "player_auras": [],
            "minion_auras": [],
        }

    def get_player_data(self, player_number):
        """Безопасный доступ к данным игрока"""
        return self.player_data.get(player_number, {})

    def get_on_summon_effect(self, effect_ref, player):
        appendable = copy.deepcopy(effect_ref)
        self.player_data["on_summon_effects"].append(appendable)

    def get_on_play_effect(self, effect_ref, player):
        appendable = copy.deepcopy(effect_ref)
        self.player_data["on_summon_effects"].append(appendable)

    def set_player_data(self, player_number, key, value):
        """Установить значение для игрока (player_number игнорируется)"""
        self.player_data[key] = value

    def update_card_drawn(self, player, number):
        self.player_data["cards_drawn"] += number


    def update_on_card_play(self, player):

        self.update_overall_played_cards(player)



    def update_on_end_turn(self, player):
        # Просто перенаправляем вызов в логику конца хода
        self.end_turn_logic.process_turn_end(player)

    def activate_on_turn_start(self, player):
        self.start_turn_logic.process_turn_start(player)


    def update_overall_played_cards(self, player):
        self.player_data["overall_played_cards"] += 1
class CharacterIcon:
    def __init__(self, gamedata, player, x, y, width, height, image_key):
        self.gamedata = gamedata
        self.player = player
        self.x = x
        self.y = y
        self.width = width
        self.height = height

        self.base_widht = self.width
        self.base_height = self.height 

        self.object_type = 'char_icon'

        # Текстуры из GameData
        self.avatar_texture = self.gamedata.текстуры["hero_icons"][image_key]

        # Центр для будущих пуль
        self.center_x = self.x + self.width // 2
        self.center_y = self.y + self.height // 2
        
        # Кэш для текстуры имени короля
        self.cached_name_texture = None
        self.cached_name = None

            # === Аура ===
        self.aura_button = None
        self.aura_display = None
    def update_aura_button(self, aura_count):
        if aura_count == 0:
            self.aura_button = None
        elif self.aura_button is None:
            btn_size = int(self.gamedata.screen_y * 0.04)
            btn = Button2(
                x=self.x + self.width //2,
                y=self.y + self.height - (btn_size //2),
                width=btn_size,
                height=btn_size,
                text="",
                text_color=(255, 255, 255),
                gamedata=self.gamedata,
                номеризображения='молния',
                text_size=20
            )
            self.aura_button = btn

    def check_aura_hover(self, mousepos):
        hovered = False

        if self.aura_button and self.aura_button.is_under_cursor(mousepos):
            hovered = True

        if hovered:
            if self.aura_display is None or self.aura_display.dying:
                auras = (self.gamedata.calculators.player_data["player_auras"] + 
                        self.gamedata.calculators.player_data["minion_auras"])
                if auras:
                    self.aura_display = AuraListDisplay(self.gamedata, auras)
        else:
            if self.aura_display and not self.aura_display.dying:
                self.aura_display.dying = True

    def update_aura_display(self):
        if self.aura_display:
            should_delete = self.aura_display.update()
            if should_delete:
                self.aura_display = None

    def is_clicked(self, mouse_pos, use_sound=True):
        if (
            self.x <= mouse_pos[0] <= self.x + self.width
            and self.y <= mouse_pos[1] <= self.y + self.height
        ):
            # if use_sound:
            # self.gamedata.play_sound ('button') ЫЫЫЫЫЫЫЫЫЫ
            return True
        else:
            return False

    def is_under_cursor(self, mouse_pos):
        return (
            self.x < mouse_pos[0] < self.x + self.width
            and self.y < mouse_pos[1] < self.y + self.height
        )

    def get_name_texture(self):
        """Возвращает текстуру с именем короля (с кэшированием)"""
        current_name = self.player.king_name
        
        # Если имя не изменилось и текстура существует - возвращаем из кэша
        if self.cached_name == current_name and self.cached_name_texture is not None:
            return self.cached_name_texture
        
        # Создаем новую текстуру
        self.cached_name = current_name
        surf = self.gamedata.font3.render(str(current_name), True, (155, 150, 135))
        self.cached_name_texture = video.Texture.from_surface(self.gamedata.renderer, surf)
        
        return self.cached_name_texture

    def draw(self):
        # 1. Аватар
        self.avatar_texture.draw(dstrect=(self.x, self.y, self.width, self.height))
        
        # 2. Имя короля (рисуем под иконкой)
        name_texture = self.get_name_texture()
        
        # Вычисляем позицию для имени (центрируем под иконкой)
        name_width = name_texture.width
        name_height = name_texture.height
        
        # Центрируем по горизонтали относительно иконки
        name_x = self.x + (self.width // 2) - (name_width // 2)
        
        # Размещаем под иконкой с небольшим отступом (5 пикселей)
        name_y = self.y  - name_height - 5
        
        name_texture.draw(dstrect=(name_x, name_y, name_width, name_height))

                # Аура кнопка
        if self.aura_button:
            self.aura_button.draw(self.gamedata.screen)

        # Аура дисплей
        if self.aura_display:
            self.aura_display.draw()



class Player:
    def __init__(self, gamedata, control, number):
        self.gamedata = gamedata
        self.game = self.gamedata.game
        self.object_type = "player"
        self.control_type = control
        self.number = number
        self.game_points_manip = GamePointsManipulator (self.gamedata,self)
        self.infl_manager = InfluenceManager (self.gamedata, self.game.get_next_influence ())

        self.king_name = self.gamedata.generate_next_king_name ()
        self.gamedata.game.previous_kings.append (self.king_name)

        self.hand = None
        self.tags = []
        self.action_points_manip = ActionPointsManipulator(self, gamedata)
        self.decks_list = []
        self.game_deck = None




        king_keys = [k for k in self.gamedata.текстуры['hero_icons'].keys() if 'король' in k]
        
        # 2. Выбираем один случайный
        random_king_key = random.choice(king_keys)

        self.char_icon = CharacterIcon(
                gamedata,
                self,
                gamedata.screen_x * 0.015,
                gamedata.screen_y * 0.82,
                gamedata.screen_y * 0.17 ,
                gamedata.screen_y * 0.17 ,
                random_king_key, # Передаем рандомный ключ
            )



    def draw(self):
        self.char_icon.draw()
        self.game_points_manip.draw ()
        self.action_points_manip.draw ()
        self.infl_manager.draw ()
    def update (self):
        self.game_points_manip.update (self.gamedata.dtmt)

    def test_create_deck(self):
        samplobj = DeckNameList(self.gamedata, self)
        self.decks_list.append(samplobj.list)

        self.game_deck = Deck(
            self, self.decks_list[0]["main_deck"]
        )
        self.game_deck.create_deck_on_match_start()
        self.draw_cards(self.hand.max_capacity)

    def spend(self, card):
            result = self.action_points_manip.spend(card.card_data.cost)
            return result

    def can_afford(self, card):
        """Простая проверка: хватит ли эликсира?"""
        return self.action_points_manip.current_actions >= card.card_data.cost

    def draw_cards(self, count=1, instant_in_slot=False):
        """Берет N карт из колоды и кладет их в руку"""
        counttttt = 0
        drawn_cards = self.game_deck.draw(count)
        drawn_list = []
        for card in drawn_cards:
            slot = self.hand.add_card(card)
            if not slot:
                # Если рука полна, отправляем в сброс (или карта сгорает)
                self.game_deck.add_to_dead_pool(card)
            else:
                if instant_in_slot:
                    card.x = slot.x
                    card.y = slot.y
                    card.visible = True
                else:
                    anim = CardDrawAnim(
                        self.gamedata, self.gamedata.anim_manager, card, slot
                    )
                    self.gamedata.anim_manager.add(anim, is_free=False)
                counttttt += 1
                drawn_list.append(card)
        self.gamedata.game.calculators.update_card_drawn(self, counttttt)
        return drawn_list

    def topdeck(self):
        # 1. Считаем, сколько карт сейчас реально в руке
        # Используем твой метод get_cards(), который возвращает список без None
        current_hand_count = len(self.hand.get_cards())
        
        # 2. Вычисляем, сколько нужно добрать до максимума
        # У тебя в Hand.max_capacity уже забито 7, можно юзать его
        max_limit = self.hand.max_capacity
        cards_to_draw = max_limit - current_hand_count
        

        self.draw_cards(cards_to_draw)



class AfterGameTimeline:
    def __init__(self, gamedata, game, player):
        self.player = player
        self.gamedata = gamedata
        self.game = game
class KingdomInfo:
    def __init__(self, gamedata, game, player):
        self.player = player
        self.gamedata = gamedata
        self.game = game
class AfterGameCardsStuff:
    def __init__(self, gamedata, game, player):
        self.player = player
        self.gamedata = gamedata
        self.game = game


class Game:
    def __init__(self, gamedata):
        self.gamedata = gamedata
        self.gamedata.game = self
        self.calculators = GameCalculators(self, gamedata)

        self.previous_kings = []
        self.name_type = self.gamedata.generate_country_type ()
        self.round = 1

        self.choice_queue = deque ()

        
        self.create_player()
        self.dialog_window = DialogWindow (self.gamedata, self.player)
        
        self.choice_window = None
        self.last_time = 0
        self.tick_rate = 60
        self.end_turn_button = self.gamedata.create_play_button(
            "game_end_turn_button", self.gamedata, "button3",self.gamedata.chosen_language['закончить ход'], 'закончить ход', 25
        )

        self.renderer = self.gamedata.renderer
        self.aura_display = None # Сюда будем класть наш дисплей
        self.tooltip_current_card_name = None
        self.tooltip_desc_texture = None
        self.selected_card = None
        self.gamedata.game = self
        
        self.choose_highlight_texture = None
        self.last_choose_targets_hash = None

        self.choice_overlay_texture = None
        self._choice_overlay_size = None

        self.event_starter = EventStarter (self.gamedata, self)
        

        self.current_time = time.time()
        self.last_time = time.time()
        self.hovered_card = None # <--- ДОБАВИТЬ ЭТУ СТРОКУ
        self.aura_player_dict = {
            0:None,
            1:None,
        }
        self.init_tooltip_cache ()
    def get_next_influence (self):
        points = 8 + (self.round * 2)
        return points
    def init_tooltip_cache(self):
        """Создает текстуры для тегов и описаний один раз"""
        
        self.cached_tags = {}
        self.cached_descriptions = {} 
    

    def update_dtmt(self):
        self.current_time = time.time()
        dt = self.current_time - self.last_time
        self.gamedata.dtmt = dt / (1 / self.tick_rate)
        self.last_time = self.current_time

    def update_highlight_texture(self):
        if self.gamedata.active_choose_effects:
            self.update_choose_highlight()
        else:
            self.choose_highlight_texture = None
            self.last_choose_targets_hash = None

    def update(self, events):
        mousepos = pygame.mouse.get_pos()
        self.update_dtmt()

        self.handle_events(events, mousepos)
        self.tech_update(mousepos)
        self.update_highlight_texture()
        self.draw(mousepos)


        self.gamedata.clock.tick(90)
    def get_or_create_tag_texture(self, tag_name):
        """
        Возвращает текстуру тега из кеша.
        Ищет перевод по ключу 't_{tag_name}' в словаре языка.
        """
        # Формируем ключ поиска (например 't_spider')
        lookup_key = f't_{tag_name}'
        

        display_name = self.gamedata.chosen_language.get(lookup_key, tag_name)
        
        # Проверяем кеш по ИМени ОТОБРАЖЕНИЯ (чтобы 'spider' и 'паук' не дублировались, если перевод один)
        if display_name in self.cached_tags:
            return self.cached_tags[display_name]
        
        # Если нет в кеше — рендерим
        surf = self.gamedata.font.render(str(display_name), True, (180, 180, 180))
        tex = video.Texture.from_surface(self.gamedata.renderer, surf)
        
        # Сохраняем в кеш
        self.cached_tags[display_name] = tex
        
        return tex

    def wrap_text(self, text, font, max_width):
        """Разбивает текст на строки по словам, не превышая max_width"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            # Проверяем ширину текущей строки с новым словом
            test_line = ' '.join(current_line + [word])
            test_width = font.size(test_line)[0]
            
            if test_width <= max_width:
                # Слово помещается
                current_line.append(word)
            else:
                # Слово не помещается - начинаем новую строку
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Если одно слово длиннее max_width, добавляем его как есть
                    lines.append(word)
                    current_line = []
        
        # Добавляем последнюю строку
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    def draw(self, mousepos):
        self.gamedata.renderer.draw_color = (7, 7, 7, 150)
        self.gamedata.renderer.clear()


        
        self.gamedata.текстуры['additional']['ai_generated_background'].alpha = 35
        self.gamedata.текстуры['additional']['ai_generated_background'].draw(dstrect = (0, 0, self.gamedata.screen_x, self.gamedata.screen_y))

        

        self.draw_bottom_panel_bg ()
        self.draw_ui_grid_lines ()

        

        curr_slot = None
        

        self.y_line.draw()
        

        
        
        
        
        
        self.dialog_window.draw ()
        self.player.draw()
        
        self.gamedata.anim_manager.update_and_draw()
        if self.choose_highlight_texture:
            self.choose_highlight_texture.draw(
                dstrect=(0, 0, self.gamedata.screen_x, self.gamedata.screen_y)
            )
        for btn in self.aura_player_dict.values():
            if btn:
                btn.draw()
        self.draw_glow ()
        
        if self.selected_card:

            self.draw_tooltip(self.selected_card)
        elif self.hovered_card:
 
            self.draw_tooltip(self.hovered_card)
        self.draw_buttons_ui()

        for slot in self.player.hand.slots:
                if not (slot.current_card == self.selected_card):
                    slot.draw()
                else:
                    curr_slot = slot
        if curr_slot:
            curr_slot.draw()

        
        self.draw_on_draw (mousepos)


        
            
        
        

        self.gamedata.renderer.present()
    def draw_ui_grid_lines(self):
        """Рисует вертикальные линии-разделители ТОЛЬКО в нижней панели (0.8Y - 1.0Y)"""
        renderer = self.gamedata.renderer
        prev_color = renderer.draw_color
        
        # Цвет линий (светло-серый, чуть ярче фона, чтобы было видно разделение зон)
        renderer.draw_color = (50, 50, 50, 255)
        
        screen_h = self.gamedata.screen_y
        screen_w = self.gamedata.screen_x
        
        # Начало линии по Y (верхняя граница нижней панели)
        start_y = int(screen_h * 0.78)
        # Высота линии (20% экрана)
        line_h = int(screen_h * 0.22)
        
        # Координаты X
        x_left = int(screen_w * 0.2)
        x_right = int(screen_w * 0.74)
        
        # Толщина линии
        line_thickness = 2 
        
        # Линия 1: на 20% ширины
        rect_1 = (x_left - line_thickness // 2, start_y, line_thickness, line_h)
        renderer.fill_rect(rect_1)
        
        # Линия 2: на 80% ширины
        rect_2 = (x_right - line_thickness // 2, start_y, line_thickness, line_h)
        renderer.fill_rect(rect_2)
        
        # Восстанавливаем цвет
        renderer.draw_color = prev_color
    def draw_bottom_panel_bg(self):
        """Рисует темную подложку в нижних 20% экрана"""
        renderer = self.gamedata.renderer
        
        # Сохраняем текущий цвет, чтобы не сломать остальную отрисовку
        prev_color = renderer.draw_color
        
        # Координаты и размеры
        # x=0, y=80% высоты, ширина=100%, высота=20%
        rect = (
            0, 
            int(self.gamedata.screen_y * 0.78), 
            self.gamedata.screen_x, 
            int(self.gamedata.screen_y * 0.22)
        )
        
        # Цвет подложки (темно-серый/черный, можно менять alpha)
        # (20, 20, 20, 255) - непрозрачный темный
        # (20, 20, 20, 200) - слегка прозрачный
        renderer.draw_color = (40, 40, 40, 255)
        
        # Рисуем прямоугольник
        renderer.fill_rect(rect)
        
        # Восстанавливаем цвет
        renderer.draw_color = prev_color
    def draw_glow(self):
        if self.selected_card:
            # 1. Получаем текущие экранные размеры карты
            # Если в классе CardInstance x, y — это верхний левый угол:
            curr_w = int(self.selected_card.width * self.selected_card.scale)
            curr_h = int(self.selected_card.height * self.selected_card.scale)
            
            # 2. Считаем размеры свечения (на 20% больше)
            glow_scale = 1.45
            glow_w = int(curr_w * glow_scale)
            glow_h = int(curr_h * glow_scale)
            
            # 3. Центрируем: вычитаем разницу размеров, деленную на 2
            # Это сдвинет верхний левый угол свечения влево и вверх относительно карты
            glow_x = self.selected_card.x - (glow_w - curr_w) // 2
            glow_y = self.selected_card.y - (glow_h - curr_h) // 2

            # 4. Рисуем свечение
            glow_tex = self.gamedata.текстуры['additional']["card_glow"]
            # Используем SDL2 Texture.draw
            glow_tex.draw(dstrect=(int(glow_x), int(glow_y), glow_w, glow_h))

            # 5. Рисуем карту ПОВЕРХ
            self.selected_card.draw()
            
    def is_texture_alive(self, texture):
        try:
            # Любая операция, которая обращается к данным текстуры
            _ = texture.width
            return True
        except:
            return False
    def draw_choice_overlay(self):
        """Рисует полупрозрачный черный квадрат на весь экран"""
        current_size = (self.gamedata.screen_x, self.gamedata.screen_y)
        
        # Если размер экрана не изменился, используем готовую текстуру (оптимизация)
        if self.choice_overlay_texture is not None and self.is_texture_alive(self.choice_overlay_texture):
            self.choice_overlay_texture.draw(dstrect=(0, 0, *current_size))
            return
        else:
            self.choice_overlay_texture = None  # сбросить мёртвую

        # Если размер изменился (или текстуры еще нет) - создаем новую
        self._choice_overlay_size = current_size
        renderer = self.gamedata.renderer

        overlay = video.Texture(renderer, current_size, target=True)

        prev_target = renderer.target
        prev_draw_color = renderer.draw_color

        renderer.target = overlay
        
        # Заливаем полупрозрачным черным (альфа 150 - можно менять для эффекта)
        renderer.draw_color = (0, 0, 0, 150) 
        renderer.clear()

        # Восстанавливаем настройки рендерера
        renderer.draw_color = prev_draw_color
        renderer.target = prev_target

        # Устанавливаем режим наложения, чтобы альфа-канал работал
        overlay.blend_mode = 1  # SDL_BLENDMODE_BLEND
        self.choice_overlay_texture = overlay

        # Рисуем
        self.choice_overlay_texture.draw(dstrect=(0, 0, *current_size))
    def draw_on_draw (self, mousepos):
        self.draw_choice (mousepos)
    def draw_choice (self, mousepos):
        if self.gamedata.active_choice and self.choice_window:
            self.draw_choice_overlay()        
            self.choice_window.draw(mousepos)
    def draw_tooltip(self, card):
        # Центрируем так же как в draw() для одной карты
        card_w = self.gamedata.basic_card_width 
        card_h = self.gamedata.basic_card_height
        
        start_x = (self.gamedata.screen_x - card_w) // 2
        center_y = (self.gamedata.screen_y // 3) - (card_h // 2)
        
        # Проверяем смену карты
        card_changed = (self.tooltip_current_card_name != card.card_data.name)
        
        if card_changed:
            self.tooltip_current_card_name = card.card_data.name
            
            self.tooltip_visual_card = VisualCard(
                gamedata=self.gamedata,
                card_data=card.card_data,
                x=start_x,
                y=center_y,
                width=card_w,
                height=card_h,
                alpha=255,
                card = card
            )
        
        if self.tooltip_visual_card:
            self.tooltip_visual_card.x = start_x
            self.tooltip_visual_card.y = center_y
            self.tooltip_visual_card.draw()

    def handle_general_effects(self, events, mousepos):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    def handle_match_effects(self, events, mousepos):
        self.pick_card(mousepos)
        for event in events:
            self.y_line.camera.handle_event(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    if self.selected_card:
                        for slot in self.player.hand.slots:
                            if slot.is_clicked(mousepos):
                                if slot.current_card == self.selected_card:
                                    self.try_play_card()
                                    if self.selected_card:
                                     self.deselect(self.selected_card)
                                    self.selected_card = None
                                    break

                    if self.end_turn_button.is_clicked(event.pos):
                        self.end_turn()

    def handle_choose_effects(self, events, mousepos):
        # Здесь мы ищем, на кого кликнули среди существ или героев
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for slot in self.y_line.slots:
                    if slot.is_clicked(event.pos):
                        if len(self.gamedata.active_choose_effects) > 0:
                            result = self.gamedata.active_choose_effects[
                                0
                            ].is_valid_target(slot.current_card)
                            if result:
                                self.gamedata.active_choose_effects[0].apply_effect(
                                    slot.current_card
                                )
                                self.choose_highlight_texture = None  # Сбрасываем
                                self.last_choose_targets_hash = None

                if self.player.char_icon.is_clicked(event.pos):
                        if len(self.gamedata.active_choose_effects) > 0:
                            result = self.gamedata.active_choose_effects[
                                0
                            ].is_valid_target(self.player)
                            if result:
                                self.gamedata.active_choose_effects[0].apply_effect(
                                    self.player
                                )
                                self.choose_highlight_texture = None  # Сбрасываем
                                self.last_choose_targets_hash = None
    def trigger_active_choice(self, choices_name, choices_list, effect, adv_name, is_info=False, title_text_key = None):

        if self.gamedata.active_choice:
            self.choice_queue.append ((choices_name, choices_list, effect, adv_name, is_info, title_text_key ))
            return
        self.gamedata.active_choice = True
        # Передаем флаг is_info дальше в класс окна
        self.choice_window = ChoiceWindow(
            self.gamedata, self.player, choices_list, choices_name, effect, adv_name, is_info=is_info, title_text_key = title_text_key
        )
        self.hovered_card = None
        self.selected_card = None
    def stop_choice_mode (self):
        self.choice_window = None
        self.gamedata.active_choice = False

        if self.choice_queue:
            new =  self.choice_queue.popleft ()
            self.trigger_active_choice (*new)

    def handle_events(self, events, mousepos):
        self.handle_general_effects(events, mousepos)
        if len(self.gamedata.active_choose_effects) > 0:
            self.handle_choose_effects(events, mousepos)
        elif self.gamedata.active_choice:
            self.handle_active_choice (events)
        else:
            # Если выбора нет — обычный геймплей
            self.handle_match_effects(events, mousepos)

    def handle_active_choice(self, events):
        """Обработка событий, когда открыто окно выбора (ивента)"""
        # Если вдруг окна нет, а флаг стоит — фиксим
        if not self.choice_window:
            self.gamedata.active_choice = False
            return

        for event in events:
        
         if self.gamedata.active_choice:
            # 1. Отправляем событие в окно выбора
            self.choice_window.handle_events(event)
            
            # 2. (Опционально) Блокируем камеру или другие общие штуки
            # Если игрок крутит колесико мыши, когда открыто окно — 
            # мы тут это событие "съедаем" и не пускаем дальше.
    def try_play_card(self):
        self.selected_card.check_choose_effects(self.y_line)

    def deselect(self, card):
        card.visual_link_to_slot_y = True

    def tech_update(self, mousepos):
        self.player.char_icon.check_aura_hover(mousepos)
        self.player.char_icon.update_aura_display()
        self.y_line.camera.update ()
        self.player.update ()
        self.dialog_window.update ()

        if self.gamedata.active_choice and self.choice_window:
            self.choice_window.update(mousepos) # Чтобы текст печатался по dtmt
        


    def end_turn(self):
        # 1. Считаем, сколько карт было разыграно за этот год
        need_noaction = False
        cards_played = self.y_line.get_total_cards_played_this_turn_no_tokens()
        
        # 2. Логика наказания через твой манипулятор эффектов
        if cards_played == 0:
            speaker = random.choice(['казначей', 'маршал', 'канцлер', 'герцог'])
            msg_key = f'наказание_бездействие_{speaker}'



            stagnation_effects = {
                'деньги': -30,
                'армия': -30,
                'поддержка элит': -30,
                'поддержка народа': -30
            }
            self.player.game_points_manip.apply_effects(stagnation_effects)
            need_noaction = True

            

            self.trigger_active_choice(
                choices_name=msg_key, 
                choices_list=[], 
                effect=None, 
                adv_name=speaker, 
                is_info=True
            )
            # Влияние НЕ добавляем
            
        elif cards_played == 1:
            # Штраф за малую активность
            lazy_effects = {
                'армия': -5,            # Армия деградирует без приказов
                'поддержка народа': -7,  # Народ не видит реформ
                'поддержка элит': -3     # Элиты скучают
            }
            self.player.game_points_manip.apply_effects(lazy_effects)
            # За одну карту всё-таки даём +1 влияния
            self.player.infl_manager.add_end_of_turn_bonus()
            
        else:
            # Нормальный ход: просто даём влияние
            self.player.infl_manager.add_end_of_turn_bonus()

        # 3. Стандартный сброс хода
        self.calculators.update_on_end_turn (self.player)
        self.player.action_points_manip.restore_per_turn()
        self.player.topdeck()
        
        self.y_line.start_new_turn()

        if need_noaction:
            noaction_card = self.gamedata.create_card_instance ( 'бездействие', noeffects=True)
            self.gamedata.game.y_line.commit_action(noaction_card)
            noaction_card.visible = True

        self.calculators.activate_on_turn_start(self.player)
        if self.y_line.current_year % 2 == 0:
         self.event_starter.roll() 

    def create_player(self):
        self.gamedata.player = []
        self.player = Player(gamedata=self.gamedata, number=0, control="human")
        self.gamedata.player = self.player

        self.player.hand = Hand(self.player, self.gamedata)

        self.calculators.init_calculations_type()
        self.calculators.make_tags_lists ()

        self.y_line = Years_Line(self.gamedata, self.player)
        self.player.y_line = self.y_line

        self.player.test_create_deck()


    def update_choose_highlight(self):
        """Создаёт текстуру затемнения с 'дырками' для валидных целей"""
        if not self.gamedata.active_choose_effects:
            self.choose_highlight_texture = None
            self.last_choose_targets_hash = None
            return

        current_context = self.gamedata.active_choose_effects[0]

        # Собираем валидные цели
        valid_rects = []

        # Слоты
        for slot in self.y_line.slots:
            if slot.current_card and current_context.is_valid_target(slot.current_card):
                valid_rects.append((slot.x, slot.y, slot.width, slot.height))

        # Игроки
        player = self.gamedata.player
        if current_context.is_valid_target(player):
            icon = player.char_icon
            valid_rects.append((icon.x, icon.y, icon.width, icon.height))

        # Оптимизация хэшем
        current_hash = hash(tuple(valid_rects))
        if current_hash == self.last_choose_targets_hash:
            return

        self.last_choose_targets_hash = current_hash

        # Если целей нет, просто затемняем всё
        if not valid_rects:
            self.choose_highlight_texture = None
            return

        # Создаем текстуру-мишень
        renderer = self.gamedata.renderer

        # Создаем новую текстуру с прозрачным фоном
        overlay = video.Texture(
            renderer, (self.gamedata.screen_x, self.gamedata.screen_y), target=True
        )

        prev_target = renderer.target
        prev_draw_color = renderer.draw_color


        renderer.target = overlay

        # 1. Заливаем всё черным с альфа=150 (полупрозрачное затемнение)
        renderer.draw_color = (0, 0, 0, 150)
        renderer.clear()


        renderer.draw_color = (0, 0, 0, 0)  # Полностью прозрачный черный

        for rect in valid_rects:
            renderer.fill_rect(rect)


        renderer.draw_color = prev_draw_color
        renderer.target = prev_target

        # Устанавливаем blend mode для самой текстуры (при отрисовке на экран)
        overlay.blend_mode = 1  # SDL_BLENDMODE_BLEND
        self.choose_highlight_texture = overlay

    def pick_card(self, mousepos):
        # Сначала сбрасываем ховер
        self.hovered_card = None
        
        # 1. Проверка руки (как было)
        if self.selected_card:
            self.deselect(self.selected_card)
            self.selected_card = None
        
        for slot in self.player.hand.slots:
            if not slot.is_empty():
                c = slot.current_card
                if slot.is_under_cursor(mousepos) and not c.is_animated:
                    self.selected_card = c
                    c.visual_link_to_slot_y = False
                    c.y = c.hand_slot.y - self.gamedata.screen_y * 0.03
                    return True
        for slot in self.y_line.visible_slots:
            if slot.current_card:
                # Считаем экранный прямоугольник карты в линии
                # Мы знаем, что draw_inside_viewport записал в slot.current_card.x/y 
                # координаты внутри вьюпорта. Нам нужно добавить X и Y самой линии.
                
                card_screen_x = self.y_line.x + slot.current_card.x
                card_screen_y = self.y_line.y + slot.current_card.y
                
                card_rect = pygame.Rect(
                    card_screen_x, 
                    card_screen_y, 
                    slot.width, 
                    slot.height
                )

                if card_rect.collidepoint(mousepos):
                    self.hovered_card = slot.current_card
                    return True
        
        
                
        return False
    def check_hover_need_delete (self):
        if self.aura_display:
            should_delete = self.aura_display.update()
            if should_delete:
                self.aura_display = None
    def check_aura_hover(self, mousepos):
        # Проверяем, наведены ли мы на какую-то кнопку ауры
        hovered_player = None
        
        if self.player.character_icon.is_aura_button_under_cursor:
            hovered_player = self.player
        
        # --- ЛОГИКА СОЗДАНИЯ И УДАЛЕНИЯ ---
        
        if hovered_player:
            # Если навели на нового игрока (или впервые)
            if self.aura_display is None or self.aura_display.player != hovered_player:
                # Удаляем старый, если есть
                self.aura_display = None
                
                # Получаем список аур игрока
                p_data = self.calculators.player_data[hovered_player.number]
                auras = p_data["player_auras"] + p_data["minion_auras"]
                
                if auras:
                    self.aura_display = AuraListDisplay(self.gamedata, auras)
                    self.aura_display.player = hovered_player # Запоминаем, чей это дисплей
        
        else:
            # Если мышь ушла с кнопки
            if self.aura_display:
                self.aura_display.dying = True # Запускаем исчезновение
                pass # ТУТ БУДЕТ ЛОГИКА ПОКАЗА ТУЛТИПА/ПОДСВЕТКИ
    def update_aura_button(self, player_number, count):
        self.gamedata.player.char_icon.update_aura_button(count)

    def draw_buttons_ui(self):
        self.end_turn_button.draw(self.gamedata.screen)