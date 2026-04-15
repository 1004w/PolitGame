import pygame
import pygame._sdl2.video as video

pygame.init()

# 1. Создаем окно и рендерер
window = video.Window("Test Blend", size=(800, 600))
renderer = video.Renderer(window)

# 2. Создаем тестовую текстуру с прозрачностью
# Рисуем на Surface полупрозрачный красный квадрат
surf = pygame.Surface((100, 100), pygame.SRCALPHA)
surf.fill((255, 0, 0, 128))  # Красный, 50% прозрачности

# Конвертим в Texture
tex = video.Texture.from_surface(renderer, surf)

# --- ТЕСТ 1: ТЕКСТУРЫ ---
print("--- ТЕСТ ТЕКСТУР ---")
print(f"Текущий blend_mode текстуры: {tex.blend_mode}")

# Попробуем поставить 0 (NONE)
tex.blend_mode = 0
renderer.clear()
tex.draw(dstrect=(50, 50, 100, 100))
renderer.present()
input("Текстура с blend_mode=0. Если квадрат ПОЛУПРОЗРАЧНЫЙ - значит 0 это BLEND. Если СПЛОШНОЙ - значит 0 это NONE.")

# Попробуем поставить 1 (BLEND)
tex.blend_mode = 1
renderer.clear()
tex.draw(dstrect=(50, 50, 100, 100))
renderer.present()
input("Текстура с blend_mode=1. Если квадрат ПОЛУПРОЗРАЧНЫЙ - значит 1 это BLEND.")


# --- ТЕСТ 2: ПРИМИТИВЫ (Renderer) ---
print("--- ТЕСТ ПРИМИТИВОВ ---")
print(f"Текущий draw_blend_mode рендерера: {renderer.draw_blend_mode}")

# Попробуем поставить 0 (NONE)
tex.blend_mode = 0
renderer.draw_blend_mode = 0
renderer.draw_color = (0, 255, 0, 128) # Зеленый, 50% прозрачности
renderer.clear()
renderer.fill_rect(pygame.Rect(200, 50, 100, 100))
renderer.present()
input("Примитив с draw_blend_mode=0. Если квадрат ПОЛУПРОЗРАЧНЫЙ - значит 0 это BLEND. Если СПЛОШНОЙ - значит 0 это NONE.")

# Попробуем поставить 1 (BLEND)
renderer.draw_blend_mode = 1
renderer.clear()
renderer.fill_rect(pygame.Rect(200, 50, 100, 100))
renderer.present()
input("Примитив с draw_blend_mode=1. Если квадрат ПОЛУПРОЗРАЧНЫЙ - значит 1 это BLEND.")

pygame.quit()