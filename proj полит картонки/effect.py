from animations import *
import copy

# ============================================================
#  ГЛОБАЛЬНЫЕ СЛОВАРИ ЭФФЕКТОВ — ВСЕ ЧИСЛА ЗДЕСЬ
# ============================================================
# Быстрый баланс: from effects_refactored import summarize; summarize()
event_aura_change = {
    'аура_война': {
        'армия': -20,
        'деньги': -10,
    },
}
instant_change = {
    # --- сбор налогов (trigger_effect, нормальный ход) ---
    'сбор_налогов_удачные': {
        'деньги': 25,
        'поддержка элит': -3,
        'поддержка народа': -8,
    },
        'строительство_колодцев': {
        'деньги': -25,
        'поддержка народа': 25,
    },
    'сбор_налогов_обычные': {
        'деньги': 20,
        'поддержка элит': -4,
        'поддержка народа': -15,
    },

    'роспуск_наёмников': {
        'армия': -25,
        'деньги': 25,

    },

        'девальвация': {
        'деньги': 20,
        'поддержка народа': -20,
        'поддержка элит': -10,
    },

    # --- укрепление границ ---
    'укрепление_границ': {
        'армия': 15,
        'деньги': -30,
        'поддержка народа': 15,
    },

    # --- торговый караван (удача) ---
    'торговый_караван_успех': {
        'армия': -8,
        'деньги': 13,
        'поддержка народа': 5,
    },
    'торговый_караван_редкий': {
        'армия': -8,
        'деньги': 20,
        'поддержка народа': 5,
    },

    # --- военные сборы ---
    'военные_сборы': {
        'деньги': -20,
        'армия': 20,
    },

    'экономическая_изоляция': {
        'деньги': -20,              # Казна теряет доходы от торговых пошлин
        'поддержка элит': 35,       # Феодалы довольны: иностранный конкурент убран, их товары теперь в дефиците и растут в цене
        'поддержка народа': -10,    # Крестьянам и горожанам стало хуже: импортного зерна/ткани нет, цены на местные взлетели
        'армия': -10
},
}

aura_change = {
    'аура_заброшенная_шахта': {
        'деньги': 15,
    },

    
}

bad_choice_change = {
    # --- штрафы / провалы — НЕ входят в базовый баланс ---

    # штраф за повторный сбор налогов за год
    'повторные_налоги': {
        'деньги': 5,
        'поддержка элит': -12,
        'поддержка народа': -18,
    },

    # торговый караван разграблен (провал)
    'торговый_караван_провал': {
        'деньги': -20,
        'армия': -20,
        'поддержка элит': -8,
    },

    # дипломатическая миссия — неудачи
    'торговое_соглашение_неудача': {
        'деньги': -10,
        'поддержка элит': -5,
    },
    'военный_союз_неудача': {
        'поддержка элит': -10,
        'поддержка народа': -5,
    },
    'демонстрация_силы_неудача': {
        'поддержка элит': -15,
        'поддержка народа': -15,
        'деньги': -10,
    },
}

choice_change = {
    # --- казнь преступника ---
    'казнь_коррупционера': {
        'деньги': 18,
        'поддержка элит': -15,
        'поддержка народа': 8,
    },
    'казнь_дезертира': {
        'армия': 10,
    },
    'казнь_революционера': {
        'поддержка народа': -20,
        'поддержка элит': 15,
    },

    # --- совет казначея: принять ---
    'совет_казначея_1_принять': {
        'деньги': 20,
        'поддержка элит': -20,
        'поддержка народа': 3,
    },
    'совет_казначея_2_принять': {
        'деньги': -30,
    },
    'совет_казначея_3_принять': {
        'деньги': 10,
        'поддержка народа': 5,
        'поддержка элит': -15,
    },

    # --- совет казначея: отклонить ---
    'совет_казначея_1_отклонить': {
        'деньги': -5,
        'поддержка народа': 5,
    },
    'совет_казначея_2_отклонить': {},
    'совет_казначея_3_отклонить': {
        'поддержка элит': 5,
        'поддержка народа': -5,
    },

    # --- совет канцлера: принять ---
    'совет_канцлера_1_принять': {
        'поддержка элит': 10,
        'поддержка народа': -15,
    },
    'совет_канцлера_2_принять': {
        'поддержка элит': 15,
        'деньги': -5,
        'поддержка народа': -10,
    },
    'совет_канцлера_3_принять': {
        'деньги': 20,
        'поддержка народа': 10,
        'поддержка элит': -10,
    },

    # --- совет канцлера: отклонить ---
    'совет_канцлера_1_отклонить': {
        'поддержка элит': -10,
        'поддержка народа': 5,
    },
    'совет_канцлера_2_отклонить': {
        'поддержка элит': -10,
        'деньги': 5,
    },
    'совет_канцлера_3_отклонить': {
        'деньги': -15,
        'поддержка народа': -5,
        'поддержка элит': 10,
    },

    # --- дипломатическая миссия: успех ---
    'торговое_соглашение_успех': {
        'деньги': 30,
        'поддержка элит': 10,
        'поддержка народа': 5,
    },
    'военный_союз_успех': {
        'армия': 20,
        'деньги': -15,
        'поддержка элит': 5,
    },
    'демонстрация_силы_успех': {
        'армия': 15,
        'поддержка элит': 15,
        'поддержка народа': 5,
    },

    # --- регулирование рынка ---
    'вольная_торговля': {
        'деньги': 20,
        'поддержка элит': 10,
        'поддержка народа': -20,
    },
    'цеховой_устав': {
        'деньги': 10,
        'поддержка элит': 25,
        'поддержка народа': -30,
    },
    'ничего_не_менять': {
        'деньги': -10,
        'поддержка элит': 5,
        'поддержка народа': -10,
    },
       # --- совет маршала: принять ---
    'совет_маршала_1_принять': {
        'армия': -15,
        'поддержка народа': 20,
        'деньги': -5,
    },
    'совет_маршала_2_принять': {
        'армия': 17,
        'деньги': -15,
    },
    'совет_маршала_3_принять': {
        'армия': 10,
        'деньги': -25,
        'поддержка элит': 10,
        'поддержка народа': 10,
    },

    # --- совет маршала: отклонить ---
    'совет_маршала_1_отклонить': {
        'поддержка народа': -15,
    },
    'совет_маршала_2_отклонить': {
        'армия': -10,
    },
    'совет_маршала_3_отклонить': {
        'поддержка элит': -5,
        'поддержка народа': -5,
    },

        'совет_маршала_4_принять': {
        'армия': 15,
        'деньги': 10,
        'поддержка элит': -20,
        'поддержка народа': 10,
    },
    'совет_маршала_4_отклонить': {
        'поддержка элит': 10,
        'армия': -5,
        'поддержка народа': -5,
        'деньги': -5,
    },
}


def summarize():
    """Быстрая сводка баланса по всем словарям."""
    from collections import Counter

    sections = [
        ("instant_change", instant_change),
        ("choice_change",  choice_change),
        ("aura_change",    aura_change),
        ("bad_choice_change (НЕ в балансе)", bad_choice_change),
    ]

    for title, dct in sections:
        total = Counter()
        print(f"\n=== {title} ===")
        for name, eff in dct.items():
            print(f"  {name:40s} {eff}")
            for stat, val in eff.items():
                total[stat] += val
        print(f"  {'ИТОГО':40s} {dict(total)}")

    # Итого только балансные
    balance_total = Counter()
    for dct in [instant_change, choice_change, aura_change]:
        for name, eff in dct.items():
            for stat, val in eff.items():
                balance_total[stat] += val
    print(f"\n{'='*60}")
    print(f"=== БАЗОВЫЙ БАЛАНС (без штрафов) ===")
    print(f"  {dict(balance_total)}")

summarize()
# ============================================================
#  ОСТАЛЬНОЙ КОД — БЕЗ ИЗМЕНЕНИЙ (кроме change_dict)
# ============================================================

def linear_score(x, min_val, max_val):
    """
    Линейно преобразует x из диапазона [min_val, max_val] в [0, 1]

    Args:
        x: входное значение
        min_val: минимальное значение (соответствует 0)
        max_val: максимальное значение (соответствует 1)

    Returns:
        float: значение от 0 до 1 (без ограничения, если x выходит за пределы)
    """
    return (x - min_val) / (max_val - min_val)




class EffectInfoMapping ():
    def __init__(self,gamedata):
        self.gamedata = gamedata
        self.gamedata.effect_mapping = self
        self.get_effect_names ()
        self.make_mapping_dict ()

    def get_effect_names (self):
        self.effects = {



                'эф_сбор_налогов': {
                'type': 'on enter',
                'order': 30,
            },

            'аура_война': {
    'type': 'on_turn_start',
    'subtype': 'aura',
    'aura_type': 'player',
    'aura_subtype': 'on_turn_start',
    'instances': 3,
    'typee': 'instances_for_turns',
    'texture_type': 'война',
},

                        'эф_роспуск_наёмников': {
                'type': 'on enter',
                'order': 30,
            },
            
                        'эф_строительство_колодцев': {
                'type': 'on enter',
                'order': 30,
            },
                        'эф_совет_маршала': {
                'type': 'on enter',
                'subtype': 'choice',
                'order': 50,
            },

            'аура_заброшенная_шахта': {
    'type': 'on_turn_start',
    'subtype': 'aura',
    'aura_type': 'player',
    'aura_subtype': 'on_turn_start',
    'instances': 3,
    'typee': 'instances_for_turns',
    'texture_type':'шахта',
},

            'эф_совет_казначея': {
    'type': 'on enter',
    'subtype': 'choice',
    'order': 50,
},
            'эф_совет_маршала': {
    'type': 'on enter',
    'subtype': 'choice',
    'order': 50,
},
            'эф_девальвация': {
                'type': 'on enter',
                'order': 30,
            },
            'эф_укрепление_границ': {
                'type': 'on enter',
                'order': 30,
            },
            'эф_торговый_караван': {
            'type': 'on enter',
            'order': 30,
        },

            'эф_казнь_преступника': {
                'type': 'on enter',
                'subtype': 'choice', # Важно: помечаем как выбираемый
                'order': 50,
            },

                        'эф_регулирование_рынка': {
                'type': 'on enter',
                'subtype': 'choice', # Важно: помечаем как выбираемый
                'order': 50,
            },

                                    'эф_военные_сборы': {
                'type': 'on enter',
                'subtype': 'choice', # Важно: помечаем как выбираемый
                'order': 50,
            },

                        'эф_совет_казначея': {
                'type': 'on enter',
                'subtype': 'choice',
                'order': 50,
            },

            'эф_совет_канцлера': {
    'type': 'on enter',
    'subtype': 'choice',
    'order': 50,
},

            'эф_дипломатическая_миссия': {
    'type': 'on enter',
    'subtype': 'choice',
    'order': 50,
},

            'эф_экономическая_изоляция': {
    'type': 'on enter',

    'order': 50,
},








        }





    def make_mapping_dict (self):
        self.mapping_dict = { #basic effect for a card


            'сбор_налогов':  ['эф_сбор_налогов'],
            'казнь_преступника':['эф_казнь_преступника'],
            'торговый_караван': ['эф_торговый_караван'],
            'регулирование_рынка':['эф_регулирование_рынка'],
            'военные_сборы':['эф_военные_сборы'],
            'укрепление_границ':['эф_укрепление_границ'],
            'дипломатическая_миссия': ['эф_дипломатическая_миссия'],
            'совет_казначея': ['эф_совет_казначея'],
            'совет_канцлера': ['эф_совет_канцлера'],
            'строительство_колодцев': ['эф_строительство_колодцев'],
            'совет_маршала': ['эф_совет_маршала'],
            'роспуск_наёмников': ['эф_роспуск_наёмников'],
            'девальвация': ['эф_девальвация'],
            'экономическая_изоляция': ['эф_экономическая_изоляция'],

            

        }
    def get_effects_for_card (self,name, card, player):
        listt = []
        for effect in self.mapping_dict[name]:
            effectt =  Effect (card, self.gamedata,player,effect,self)
            listt.append (effectt)
        return listt
    def get_particular_effect (self, name, card, player):
        effect = self.effects[name]
        return Effect (None, self.gamedata,player,name,self)
    def get_particular_effect_on_this_card (self, name, card, player):
        effect = self.effects[name]
        return Effect (None, self.gamedata,player,name,self)


class Effect:
    def __init__ (self, card, gamedata, player, name,  effect_info_mapping):
        self.card = card
        self.subtype = 'not_choosable' #потом если что перезапишем
        self.gamedata = gamedata
        self.effect_info_mapping = effect_info_mapping
        self.player = player
        self.name = name
        self.order = None
        self.instances = None
        self.calculators = self.gamedata.calculators
        self.get_additional_info ()

    def call_basic_buff_anim(self, target_card, value, on_end_value):
        """
        Создает связку из двух анимаций: Пульсация (увеличение) + Вылетающие цифры.
        Автоматически добавляет их в менеджер.
        """
        # 1. Анимация пульсации (увеличение и уменьшение)
        pulse = ScalePulseAnim(
            self.gamedata,
            self.gamedata.anim_manager,
            "buff_pulse",
            ref=target_card,
            target_scale=1.15,  # Увеличим на 15%
            speed=0.01           # Скорость пульсации
        )

        # 2. Анимация цифр
        digits = TextPopupAnim(
            self.gamedata,
            self.gamedata.anim_manager,
            "buff_text",
            ref=target_card,
            value=value,
            on_end_value=on_end_value,
            mode='damage_buff' # Зеленые цифры с плюсиком
        )

        # 3. Запускаем их ОДНОВРЕМЕННО, добавив списком
        self.gamedata.anim_manager.add([pulse, digits])
    def get_additional_info (self):

        add_info = self.effect_info_mapping.effects[self.name]

        for key, value in add_info.items ():
            if key == 'type':
                self.type = value
            elif key == 'order':
                self.order = value
            elif key == 'instances':
                self.instances = value
            elif key == 'typee':
                self.typee = value
            elif key == 'choosable_info':
                self.choosable_info = value
            elif key == 'aura_type':
                self.aura_type = value
            elif key == 'aura_subtype':
                self.aura_subtype = value
            elif key == 'texture_type':
                self.texture_type = value

            if key == 'texture_type':
                from cards_systems import CardInstance
                self.texture_type = value

                # ЛОГИКА СОЗДАНИЯ КАРТЫ ДЛЯ ВИЗУАЛА
                if value == 'self ref':
                    # Показываем саму карту-источник (но создаем чистую копию)
                    self.visual_card = CardInstance(self.gamedata, self.player,self.card.name, noeffects = True)
                else:
                    # Создаем токен по имени из texture_type (например, 'spider_poison')
                    self.visual_card = CardInstance( self.gamedata, self.player, value, noeffects = True)

            if key == 'subtype':
                self.subtype = value



    def trigger_effect(self, source = None):
        # Получаем данные текущего игрока
        player_data = self.calculators.get_player_data(self.player.number)

        if self.name == 'эф_сбор_налогов':

            # Проверяем, собирали ли уже налоги в этом году
            if self.gamedata.game.y_line.was_card_played_this_turn('сбор_налогов', True):
                change_dict = bad_choice_change['повторные_налоги']
                self.player.game_points_manip.apply_effects(change_dict)
                self.gamedata.game.dialog_window.start_message(
                    self.gamedata.chosen_language['повторные_налоги'], 'казначей'
                )
                self.gamedata.game.trigger_active_choice(
                choices_name='повторные_налоги',
                choices_list=[],
                effect=None,
                adv_name='казначей',
                is_info=True
            )
            else:

                if self.player.game_points_manip.points['деньги'] < 30:
                    additional_luck = -0.2
                else:
                    additional_luck = 0.0

                if random.random() > 0.9 + additional_luck:
                    change_dict = instant_change['сбор_налогов_удачные']
                    self.player.game_points_manip.apply_effects(change_dict)

                    if additional_luck == 0.0:
                        self.gamedata.game.dialog_window.start_message(self.gamedata.chosen_language['удачные налоги'], 'казначей')
                    else:
                        self.gamedata.game.dialog_window.start_message(self.gamedata.chosen_language['удачные налоги2'], 'казначей')
                else:
                    change_dict = instant_change['сбор_налогов_обычные']
                    self.player.game_points_manip.apply_effects(change_dict)
                    self.gamedata.game.dialog_window.start_message(self.gamedata.chosen_language['обычные налоги'], 'казначей')
        elif self.name == 'эф_экономическая_изоляция':
            change_dict = instant_change['экономическая_изоляция']
            self.player.game_points_manip.apply_effects(change_dict)
            self.gamedata.game.dialog_window.start_message(
                self.gamedata.chosen_language['экономическая_изоляция_успех'], 'казначей'
            )
        elif self.name == 'эф_строительство_колодцев':
            change_dict = instant_change['строительство_колодцев']
            self.player.game_points_manip.apply_effects(change_dict)
            self.gamedata.game.dialog_window.start_message(
                self.gamedata.chosen_language['строительство_колодцев_успех'], 'канцлер'
            )
        elif self.name == 'эф_роспуск_наёмников':
            change_dict = instant_change['роспуск_наёмников']
            self.player.game_points_manip.apply_effects(change_dict)
            self.gamedata.game.dialog_window.start_message(
                self.gamedata.chosen_language['роспуск_наёмников_успех'], 'казначей'
            )
        elif self.name == 'эф_совет_маршала':
            pool = ['совет_маршала_1', 'совет_маршала_2', 'совет_маршала_3', 'совет_маршала_4']
            self.chosen_advice = random.choice(pool)

            choices = ['ch_принять_совет', 'ch_отклонить_совет']

            self.gamedata.game.trigger_active_choice(
                self.chosen_advice,
                choices,
                effect=self,
                adv_name='маршал'
            )
        elif self.name == 'эф_совет_казначея':
            # Пул возможных советов
            pool = ['совет_казначея_1', 'совет_казначея_2', 'совет_казначея_3'] #['совет_казначея_2'] #

            # Запоминаем какой совет выпал, чтобы потом обработать
            self.chosen_advice = random.choice(pool)

            choices = ['ch_принять_совет', 'ch_отклонить_совет']

            self.gamedata.game.trigger_active_choice(
                self.chosen_advice,
                choices,
                effect=self,
                adv_name='казначей'
            )

        elif self.name == 'эф_совет_канцлера':
            pool = ['совет_канцлера_1', 'совет_канцлера_2', 'совет_канцлера_3']
            self.chosen_advice = random.choice(pool)

            choices = ['ch_принять_совет', 'ch_отклонить_совет']

            self.gamedata.game.trigger_active_choice(
                self.chosen_advice,
                choices,
                effect=self,
                adv_name='канцлер'
            )
        elif self.name == 'эф_укрепление_границ':


            change_dict = instant_change['укрепление_границ']
            self.player.game_points_manip.apply_effects(change_dict)

            self.gamedata.game.dialog_window.start_message(
                    self.gamedata.chosen_language['укрепление_границ_успех'], 'маршал'
                )
        elif self.name == 'эф_девальвация':
            change_dict = instant_change['девальвация']
            self.player.game_points_manip.apply_effects(change_dict)
            self.gamedata.game.dialog_window.start_message(
                self.gamedata.chosen_language['девальвация_успех'], 'казначей'
            )

        elif self.name == 'эф_торговый_караван':
            army = self.player.game_points_manip.points['армия']

            # Линейная прогрессия: 20 армия = 0%, 45 армия = 100%
            success_chance = max(0.0, min(1.0, (army - 15) / 30))

            success_chance += random.uniform(-0.05, 0.05)  # Плюс-минус 15%
            success_chance = max(0.0, min(1.0, success_chance))

            if random.random() < success_chance:
                # Успех!
                rare_chance = 0.25

                if self.player.game_points_manip.points['деньги'] < 20:
                    rare_chance += 0.15

                if random.random() < rare_chance:
                    change_dict = instant_change['торговый_караван_редкий']
                    self.gamedata.game.dialog_window.start_message(
                        self.gamedata.chosen_language['торговый_караван_редкий'], 'казначей'
                    )
                else:
                    change_dict = instant_change['торговый_караван_успех']
                    self.gamedata.game.dialog_window.start_message(
                        self.gamedata.chosen_language['торговый_караван_успех'], 'казначей'
                    )
                self.player.game_points_manip.apply_effects(change_dict)
            else:
                # Провал — охрана не справилась
                change_dict = bad_choice_change['торговый_караван_провал']
                self.player.game_points_manip.apply_effects(change_dict)
                self.gamedata.game.dialog_window.start_message(
                    self.gamedata.chosen_language['торговый_караван_разграблен'], 'казначей'
                )
        elif self.name == 'эф_казнь_преступника':
            # Формируем список ключей для кнопок (из self.russian)
            choices = [
                'ch_казнь_коррупционера',
                'ch_казнь_дезертира',
                'ch_казнь_революционера'
            ]

            # Если хочешь хардкорности, можно проверить условие:
            # if self.player.stats['тиран'] > 10: choices.append('ch_массовая_чистка')

            # Вызываем окно. Передаем заголовок и список кнопок.
            # Обязательно передаем self (этот эффект), чтобы окно знало, где вызвать ответ.
            self.gamedata.game.trigger_active_choice(
                'выбор_казни_текст',
                choices,
                effect=self,
            adv_name = 'канцлер'
            )
        elif self.name == 'эф_дипломатическая_миссия':

            choices = [
                'ch_торговое_соглашение',
                'ch_военный_союз',
                'ch_демонстрация_силы',
            ]

            self.gamedata.game.trigger_active_choice(
                'дипломатическая_миссия_текст',
                choices,
                effect=self,
                adv_name='канцлер'
            )
        elif self.name == 'эф_регулирование_рынка':
            choices = [
                'ch_вольная_торговля',
                'ch_цеховой_устав',
                'ch_ничего_не_менять'  # <--- Добавляем третью кнопку
            ]

                # Вызываем окно выбора.
                # 'выбор_рынка_текст' — это заголовок в локализации
            self.gamedata.game.trigger_active_choice(
                    'выбор_рынка_текст',
                    choices,
                    effect=self,
            adv_name = 'казначей'
                )
        elif self.name == 'эф_военные_сборы':
                change_dict = instant_change['военные_сборы']

                self.player.game_points_manip.apply_effects(change_dict)
                self.gamedata.game.dialog_window.start_message(
                    self.gamedata.chosen_language['военные_сборы_успех'], 'маршал'
                )



    def trigger_choice(self, choice_name):
        """Обработка результата выбора"""
        if choice_name in ['ch_казнь_коррупционера', 'ch_казнь_дезертира', 'ch_казнь_революционера']:

            key_map = {
                'ch_казнь_коррупционера': 'казнь_коррупционера',
                'ch_казнь_дезертира':     'казнь_дезертира',
                'ch_казнь_революционера': 'казнь_революционера',
            }
            speaker_map = {
                'ch_казнь_коррупционера': 'канцлер',
                'ch_казнь_дезертира':     'маршал',
                'ch_казнь_революционера': 'герцог',
            }

            change_dict = choice_change[key_map[choice_name]]
            self.player.game_points_manip.apply_effects(change_dict)

            msg_key = key_map[choice_name]
            final_text = self.gamedata.chosen_language.get(msg_key, "Приговор приведен в исполнение.")
            self.gamedata.game.dialog_window.start_message(final_text, speaker_map[choice_name])

        elif choice_name in ['ch_принять_совет', 'ch_отклонить_совет']:

            advice_id = self.chosen_advice

            if choice_name == 'ch_принять_совет':
                change_dict = choice_change[advice_id + '_принять']

                if advice_id == 'совет_казначея_2':
                    aura_effect = self.effect_info_mapping.get_particular_effect('аура_заброшенная_шахта', self.card, self.player)
                    self.calculators.add_aura(self.player, aura_effect)
            else:  # отклонить
                change_dict = choice_change[advice_id + '_отклонить']

            self.player.game_points_manip.apply_effects(change_dict)
            msg_key = advice_id + '_принять' if choice_name == 'ch_принять_совет' else advice_id + '_отклонить'

            # Определяем какого советника слушать
            if 'казначея' in advice_id:
                adv = 'казначей'
            elif 'канцлера' in advice_id:
                adv = 'канцлер'
            elif 'маршала' in advice_id:
                adv = 'маршал'

            self.gamedata.game.dialog_window.start_message(
                self.gamedata.chosen_language[msg_key], adv
            )
        elif choice_name in ['ch_торговое_соглашение', 'ch_военный_союз', 'ch_демонстрация_силы']:

                if choice_name == 'ch_торговое_соглашение':
                    min_gold = 50
                    max_gold = 110
                    current_gold = self.player.game_points_manip.points['деньги']

                    if random.random() < linear_score(current_gold, min_gold, max_gold):
                        change_dict = choice_change['торговое_соглашение_успех']
                        self.player.game_points_manip.apply_effects(change_dict)
                        msg = self.gamedata.chosen_language['торговое_соглашение_успех']
                        self.gamedata.game.dialog_window.start_message(msg, 'казначей')
                    else:
                        change_dict = bad_choice_change['торговое_соглашение_неудача']
                        self.player.game_points_manip.apply_effects(change_dict)
                        msg = self.gamedata.chosen_language['торговое_соглашение_неудача']
                        self.gamedata.game.dialog_window.start_message(msg, 'казначей')

                elif choice_name == 'ch_военный_союз':
                    min = 50
                    max = 110
                    current = self.player.game_points_manip.points['армия']

                    if random.random() < linear_score(current, min, max):
                        change_dict = choice_change['военный_союз_успех']
                        self.player.game_points_manip.apply_effects(change_dict)
                        msg = self.gamedata.chosen_language['военный_союз_успех']
                        self.gamedata.game.dialog_window.start_message(msg, 'маршал')
                    else:
                        change_dict = bad_choice_change['военный_союз_неудача']
                        self.player.game_points_manip.apply_effects(change_dict)
                        msg = self.gamedata.chosen_language['военный_союз_неудача']
                        self.gamedata.game.dialog_window.start_message(msg, 'герцог')

                elif choice_name == 'ch_демонстрация_силы':
                    min_score = 70
                    max_score = 110
                    x = self.player.game_points_manip.points['армия']

                    if random.random() < linear_score(x, min_score, max_score):
                        change_dict = choice_change['демонстрация_силы_успех']
                        self.player.game_points_manip.apply_effects(change_dict)
                        self.gamedata.game.dialog_window.start_message(
                            self.gamedata.chosen_language['демонстрация_силы_успех'], 'маршал'
                        )
                    else:
                        change_dict = bad_choice_change['демонстрация_силы_неудача']
                        self.player.game_points_manip.apply_effects(change_dict)
                        self.gamedata.game.dialog_window.start_message(
                            self.gamedata.chosen_language['демонстрация_силы_неудача'], 'маршал'
                        )
        elif  choice_name in ['ch_вольная_торговля', 'ch_цеховой_устав', 'ch_ничего_не_менять']:

            key_map = {
                'ch_вольная_торговля':  'вольная_торговля',
                'ch_цеховой_устав':    'цеховой_устав',
                'ch_ничего_не_менять': 'ничего_не_менять',
            }

            change_dict = choice_change[key_map[choice_name]]
            self.player.game_points_manip.apply_effects(change_dict)
            self.gamedata.game.dialog_window.start_message(
                self.gamedata.chosen_language[key_map[choice_name] + '_успех'], 'казначей'
            )


    def trigger_on_choose_effects (self,target):
        pass
    def trigger_summon_effect (self,card,player):
        if self.name == 'паучье восстановление' and player == self.player:
            if 'паук' in card.card_data.tags:
                self.player.elixir_manip.restore (25)
                return True
        return False
    def trigger_aura(self, target=None):
        if  self.name == 'аура_заброшенная_шахта':

            change_dict = aura_change['аура_заброшенная_шахта']
            self.player.game_points_manip.apply_effects(change_dict)

            event_card = self.gamedata.create_card_instance ( 'шахта', noeffects=True)
            self.gamedata.game.y_line.commit_action(event_card)
            event_card.visible = True

            show_anim = AuraCardShowAnim(
                    self.gamedata,
                    self.gamedata.anim_manager,
                    self.visual_card, # Передаем заранее созданную карту
                    linked_anims=None # Связываем жизненный цикл
                )
            self.gamedata.anim_manager.add([show_anim], is_free=False)
        elif self.name == 'аура_война':
                change_dict = event_aura_change['аура_война']
                self.player.game_points_manip.apply_effects(change_dict)

                event_card = self.gamedata.create_card_instance('война', noeffects=True)

                show_anim = AuraCardShowAnim(
                    self.gamedata,
                    self.gamedata.anim_manager,
                    event_card, # Передаем заранее созданную карту
                    linked_anims=None # Связываем жизненный цикл
                )
                self.gamedata.game.y_line.commit_action(event_card)
                event_card.visible = True

    def __deepcopy__(self, memo):
        # Создаем новый экземпляр без вызова __init__, чтобы не перезаписывать данные
        cls = self.__class__
        result = cls.__new__(cls)
        memo[id(self)] = result

        # Список полей, которые копируем просто как ССЫЛКИ
        keep_as_ref = {'card', 'gamedata', 'player', 'calculators', 'effect_info_mapping'}

        for k, v in self.__dict__.items():
            if k in keep_as_ref:
                # Просто копируем ссылку
                setattr(result, k, v)
            else:
                # Остальное (строки, числа, списки параметров) копируем честно
                setattr(result, k, copy.deepcopy(v, memo))

        return result


EVENTS = {
    # --- Война: долговременная аура, нет мгновенного эффекта ---
    'война': {
        'type': 'info',               # 'info' = просто нажать "да", 'choice' = выбрать вариант
        'token': 'ссобытие',          # токен карты для визуала (по умолчанию 'ссобытие')
        'adv_name': 'маршал',         # советник, объявляющий событие
        'text_key': 'событие_война',  # ключ локализации текста события
        'aura': 'аура_война',         # запускает ауру, которая тянет статы каждый ход
        'weight': 5,               # базовый шанс срабатывания за ход
             # минимальный номер хода, когда может случиться
    },

    # --- Эпидемия: мгновенный удар по народу и армии ---
    'эпидемия': {
        'type': 'info',
        'token': 'ссобытие',
        'adv_name': 'канцлер',
        'text_key': 'событие_эпидемия',
        'instant': 'эпидемия_эффект', # ключ в event_change для мгновенного эффекта
        'weight': 5,

    },

    # --- Набег кочевников: мгновенный удар по всем фронтам ---
    'набег_кочевников': {
        'type': 'info',
        'token': 'ссобытие',
        'adv_name': 'маршал',
        'text_key': 'событие_набег',
        'instant': 'набег_эффект',
        'weight': 5,

    },

    

    # --- Засуха: выбор — помочь крестьянам или сэкономить ---
    'засуха': {
        'type': 'choice',
        'token': 'ссобытие',
        'adv_name': 'казначей',
        'text_key': 'событие_засуха',
        'choices': ['ch_помощь_крестьянам', 'ch_оставить_как_есть'],
        'weight': 5,

    },

    # --- Бунт крестьян: выбор — подавить или пойти навстречу ---
    'бунт_крестьян': {
        'type': 'choice',
        'token': 'ссобытие',
        'adv_name': 'канцлер',
        'text_key': 'событие_бунт',
        'choices': ['ch_подавить_бунт', 'ch_прислушаться_к_жалобам'],
        'weight': 5,

    },
}


# =========================================================================
# 2. СЛОВАРИ ЭФФЕКТОВ СОБЫТИЙ
# =========================================================================

# Мгновенные эффекты для info-событий и эффекты выборов для choice-событий
event_change = {
    # --- Мгновенные эффекты (info-события) ---
    'эпидемия_эффект': {
        'поддержка народа': -25,
        'армия': -10,
    },
    'набег_эффект': {
        'армия': -15,
        'поддержка народа': -15,
        'деньги': -10,
    },

    'набег_отбит_эффект': {
        'армия':5,
        'поддержка народа': 5,
        'деньги': 0,
    },

    # --- Эффекты выборов (choice-события: засуха) ---
    'ch_помощь_крестьянам': {
        'деньги': -30,
        'поддержка народа': 20,
    },
    'ch_оставить_как_есть': {
        'поддержка народа': -20,
    },

    # --- Эффекты выборов (choice-события: бунт крестьян) ---
    'ch_подавить_бунт': {
        'поддержка народа': -25,
        'армия': -10,
        'поддержка элит': 15,
    },
    'ch_прислушаться_к_жалобам': {
        'деньги': -15,
        'поддержка народа': 15,
        'поддержка элит': -15,
    },
}



bad_events_pool = [ 'война', 'эпидемия', 'набег_кочевников', 'засуха']
neutral_events_pool = ['бунт_крестьян']
class EventEffect:
    def __init__(self, gamedata, player, event_id):
        self.gamedata = gamedata
        self.player = player
        self.event_id = event_id

    def trigger_choice(self, choice_name):
        change_dict = event_change.get(choice_name, {})
        self.player.game_points_manip.apply_effects(change_dict)
class EventStarter:
    def __init__(self, gamedata, game):
        self.gamedata = gamedata
        self.player = self.gamedata.player
        self.game = game
    

    def change_effect_if_needed (self,event_data, event_type,  event_name):

        if event_name == 'набег_кочевников':
            if self.gamedata.game.y_line.check_recent_cards('укрепление_границ',3):
                event_data['text_key'] = 'набег_отбит_эффект'
                event_data['instant'] = 'набег_отбит_эффект'


            



        return event_data, event_type, event_name
    def get_adjusted_weights(self, pool):
        """
        Возвращает список весов для переданного пула событий, 
        корректируя их в зависимости от статов игрока.
        """
        weights = []
        stats = self.player.game_points_manip.points
        
        for event_name in pool:
            base_weight = EVENTS[event_name]['weight']
            
            # === ЛОГИКА ДЛЯ БУНТА КРЕСТЬЯН ===
            if event_name == 'бунт_крестьян':
                support = stats['поддержка народа']
                
                # Если поддержка высокая (>80), бунты крайне редки
                if support > 100:
                    base_weight = 0
                # Если поддержка низкая (<40), бунты очень часты
                elif support < 50:
                    base_weight *= 3.0 
                # Если критически низкая (<20), бунт почти гарантирован при выборе neutral
                elif support < 20:
                    base_weight *= 5.0

            # Сюда можно добавить логику для других событий
            # например, для 'война' если армия слабая
            
            weights.append(base_weight)
            
        return weights

    def roll(self):
        event_type = self._choose_event_type()
        event_data, event_type,  event_name = self.choose_event_from_event_type (event_type)
        event_data, event_type,  event_name = self.change_effect_if_needed (event_data, event_type,  event_name)

        self._start_event(event_data, event_type, event_name)

    def _choose_event_type(self):
        bad_weight = 50
        neutral_weight = 50

        stats = self.player.game_points_manip.points
        total = sum(stats.values())

        if total > random.randint(270, 350):
            bad_weight += 120

        if any(v <= 25 for v in stats.values()):
            neutral_weight += 30

        if total < 250:
            neutral_weight += 40

        event_type = random.choices(
            ['bad', 'neutral'],
            weights=[bad_weight, neutral_weight],
            k=1
        )[0]

        return event_type
    

    def choose_event_from_event_type(self, event_type):
        if event_type == 'bad':
            pool = bad_events_pool
        else:
            pool = neutral_events_pool

        # === ИСПОЛЬЗУЕМ ДИНАМИЧЕСКИЕ ВЕСА ===
        weights = self.get_adjusted_weights(pool)
        
        # Защита от нулевых весов (random.choices не любит сплошные нули)
        if sum(weights) == 0:
            weights = [1] * len(pool)

        event_name = random.choices(pool, weights=weights, k=1)[0]
        event_data = EVENTS[event_name]

        return event_data,event_type,  event_name

    def _start_event(self, event_data,event_type,event_name ):
        



        kind = event_data['type']

        if kind == 'info':
            token_name = event_data.get('token', 'ссобытие')
            card = self.gamedata.create_card_instance(token_name, noeffects=True)
            card.visible = True
            card.event_title_key = event_data['text_key'] + '_title'
            self.gamedata.game.y_line.commit_action(card)

            instant_key = event_data.get('instant')
            if instant_key:
                change_dict = event_change.get(instant_key, {})
                self.player.game_points_manip.apply_effects(change_dict)

            aura_key = event_data.get('aura')
            if aura_key:
                aura_effect = self.gamedata.effect_mapping.get_particular_effect(aura_key, None, self.player)
                self.gamedata.calculators.add_aura(self.player, aura_effect)

            self.game.trigger_active_choice(
                choices_name=event_data['text_key'],
                choices_list=[],
                effect=None,
                adv_name=event_data['adv_name'],
                is_info=True,
                title_text_key='событие',
            )

        elif kind == 'choice':
            token_name = event_data.get('token', 'ссобытие')
            card = self.gamedata.create_card_instance(token_name, noeffects=True)
            card.event_title_key = event_data['text_key'] + '_title'
            card.visible = True
            self.gamedata.game.y_line.commit_action(card)

            event_effect = EventEffect(self.gamedata, self.player, event_name)

            self.game.trigger_active_choice(
                choices_name=event_data['text_key'],
                choices_list=event_data['choices'],
                effect=event_effect,
                adv_name=event_data['adv_name'],
                title_text_key='событие',
            )