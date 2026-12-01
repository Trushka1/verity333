DEFAULT_SIZE = (420, 400)
MIN_SIZE = (350, 340)


def parse_window_size(width_text, height_text, maximum):
    try:
        width, height = int(width_text), int(height_text)
    except ValueError:
        raise ValueError("Ширина и высота должны быть целыми числами") from None

    max_width, max_height = maximum
    if not (MIN_SIZE[0] <= width <= max_width and MIN_SIZE[1] <= height <= max_height):
        raise ValueError(
            f"Ширина: {MIN_SIZE[0]}–{max_width}, высота: {MIN_SIZE[1]}–{max_height} пкс"
        )
    return width, height
