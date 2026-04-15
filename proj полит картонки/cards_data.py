
import copy
class Card:
    def __init__(self, name, id, gamedata, game):
        self.name = name
        self.id = id
        self.gamedata = gamedata
        self.game = game
        self.effects = []
        self.current_slot = None

        self.lifesteal = 0

    def __deepcopy__(self, memo):
        # 1. Создаем новый объект того же класса без вызова __init__
        cls = self.__class__
        result = cls.__new__(cls)
        memo[id(self)] = result

        # 2. Копируем все атрибуты вручную
        for k, v in self.__dict__.items():
            # Если это системные ссылки — НЕ копируем их глубоко, просто копируем ссылку
            if k in [
                "gamedata",
                "game",
                "current_slot",
            ]:
                setattr(result, k, v)
            else:
                # Все остальное (статы, эффекты, списки) копируем по-честному
                setattr(result, k, copy.deepcopy(v, memo))

        return result


class BasicCard(Card):
    def __init__(self, name, id, gamedata, game):
        super().__init__(name, id, gamedata, game)
        self.card_type = "basic_card"
        self.occupies_slot = True


class казнь_преступника(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "казнь_преступника"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта",'выбор эффекта']
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)

class сбор_налогов(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "сбор_налогов"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта"]
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)

class роспуск_наёмников(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "роспуск_наёмников"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта"]
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)
class торговый_караван(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "торговый_караван"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта"]
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)

class регулирование_рынка(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1 # Сделаем чуть дороже налогов, это серьезная реформа
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "регулирование_рынка"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта",'выбор эффекта']
        self.eternal_type = 'once_per_game'
        super().__init__(name, id, gamedata, game)

 
class военные_сборы(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "военные_сборы"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта",'выбор эффекта']
        self.eternal_type = 'once_per_game'
        super().__init__(name, id, gamedata, game)


class укрепление_границ(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "укрепление_границ"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта",]
        self.eternal_type = 'normal'
        super().__init__(name, id, gamedata, game)
class строительство_колодцев(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "строительство_колодцев"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта",]
        self.eternal_type = 'normal'
        super().__init__(name, id, gamedata, game)

class дипломатическая_миссия(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "дипломатическая_миссия"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'выбор эффекта']
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)
class шахта(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 0
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "шахта"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'токен']
        self.eternal_type = 'token'
        super().__init__(name, id, gamedata, game)


class ссобытие(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 0
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "ссобытие"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'токен','событие']
        self.eternal_type = 'token'
        super().__init__(name, id, gamedata, game)

class война(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 0
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "война"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'токен','событие']
        self.eternal_type = 'token'
        super().__init__(name, id, gamedata, game)

class бездействие(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 0
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "бездействие"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'токен']
        self.eternal_type = 'token'
        super().__init__(name, id, gamedata, game)

class девальвация(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "девальвация"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта"]
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)

class совет_казначея(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "совет_казначея"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'выбор эффекта', 'совет']
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)


class совет_канцлера(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "совет_канцлера"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'выбор эффекта', 'совет']
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)

class совет_маршала(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "совет_маршала"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта", 'выбор эффекта', 'совет']
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)


class экономическая_изоляция(BasicCard):
    def __init__(self, gamedata, game):
        self.initialise_data(gamedata, game)
        self.cost = 1
        self.initial_cost = self.cost
        self.no_active_buffs_cost = self.cost

    def initialise_data(self, gamedata, game):
        name = "экономическая_изоляция"
        id = gamedata.id_mapping.get_id(name)
        self.tags = ["карта",]
        self.eternal_type = 'eternal'
        super().__init__(name, id, gamedata, game)

class CardFactory:
    @staticmethod
    def create_card(name, gamedata, game):
        # Ищем класс в глобальной области видимости
        if name in globals():
            card_class = globals()[name]
            return card_class(gamedata, game)
        raise ValueError(f"Unknown card: {name}")