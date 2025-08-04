import os

from PIL import Image, ImageDraw, ImageFont


# --- Configuration extracted from JSON -----------------------------------------------------
WIDTH, HEIGHT = 1440, 900

COLOR_PALETTE = {
    "primary": "#1976D2",
    "secondary": "#5A5A7A",
    "background": "#FFFFFF",
    "sidebarBackground": "#F5F5F7",
    "activeItem": "#E8E4F3",
    "nestedItem": "#F0EDF7",
    "text": "#333333",
    "textSecondary": "#757575",
    "border": "#E0E0E0",
    "accent": "#FFA726",
}

HEADER_HEIGHT = 64
SIDEBAR_WIDTH = 260
ITEM_HEIGHT = 56

SIDEBAR_ITEMS = [
    ("Dashboard", False, None),
    ("My Tasks", True, COLOR_PALETTE["activeItem"]),
    ("Assigned Task List", False, COLOR_PALETTE["nestedItem"]),
    ("Assigned Require...", False, None),
    ("Leave Management", False, None),
]

TABLE_HEADERS = [
    ("Task Id", 0.15),
    ("Status", 0.15),
    ("Task Description", 0.35),
    ("Assigned By", 0.20),
    ("Deadline Date", 0.15),
]

# -------------------------------------------------------------------------------------------

def load_font(size: int) -> ImageFont.FreeTypeFont:
    """Utility to load a default TrueType font at the requested size."""
    try:
        # Pillow comes with DejaVuSans
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except Exception:
        return ImageFont.load_default()


def draw_sidebar(draw: ImageDraw.Draw, font_reg: ImageFont.FreeTypeFont):
    """Draws the left sidebar with items."""
    # Sidebar background
    draw.rectangle((0, HEADER_HEIGHT, SIDEBAR_WIDTH, HEIGHT), fill=COLOR_PALETTE["sidebarBackground"])

    y = HEADER_HEIGHT
    for label, is_active, custom_bg in SIDEBAR_ITEMS:
        bg_color = custom_bg if custom_bg else COLOR_PALETTE["sidebarBackground"]
        draw.rectangle((0, y, SIDEBAR_WIDTH, y + ITEM_HEIGHT), fill=bg_color)

        text_color = COLOR_PALETTE["primary"] if is_active else COLOR_PALETTE["textSecondary"]
        text_x = 20  # padding-left inside sidebar
        text_y = y + (ITEM_HEIGHT - font_reg.getsize(label)[1]) // 2
        draw.text((text_x, text_y), label, fill=text_color, font=font_reg)
        y += ITEM_HEIGHT


def draw_header(draw: ImageDraw.Draw, font_bold: ImageFont.FreeTypeFont, font_small: ImageFont.FreeTypeFont):
    """Draws the top application header."""
    draw.rectangle((0, 0, WIDTH, HEADER_HEIGHT), fill=COLOR_PALETTE["secondary"])

    # Brand text
    brand = "Olive"
    subtitle = "Transaction Intelligence"

    brand_x, brand_y = 20, 10
    draw.text((brand_x, brand_y), brand, fill=COLOR_PALETTE["background"], font=font_bold)
    draw.text((brand_x, brand_y + 28), subtitle, fill=COLOR_PALETTE["accent"], font=font_small)

    # User avatar
    avatar_radius = 20
    avatar_center_x = WIDTH - avatar_radius - 20
    avatar_center_y = HEADER_HEIGHT // 2
    draw.ellipse(
        (
            avatar_center_x - avatar_radius,
            avatar_center_y - avatar_radius,
            avatar_center_x + avatar_radius,
            avatar_center_y + avatar_radius,
        ),
        fill=COLOR_PALETTE["accent"],
    )


def draw_main_content(draw: ImageDraw.Draw, font_bold: ImageFont.FreeTypeFont, font_reg: ImageFont.FreeTypeFont):
    """Draws the main workspace area: title, tabs, and empty table state."""
    main_x0 = SIDEBAR_WIDTH
    main_y0 = HEADER_HEIGHT
    main_x1, main_y1 = WIDTH, HEIGHT

    # Title
    title = "Welcome to Your Task"
    title_x = main_x0 + 40
    title_y = main_y0 + 30
    draw.text((title_x, title_y), title, fill=COLOR_PALETTE["text"], font=font_bold)

    # Tabs configuration
    tabs = [
        ("OPEN", True),
        ("IN PROGRESS", False),
        ("PENDING", False),
        ("COMPLETED", False),
    ]
    tab_y = title_y + 50
    tab_x = title_x
    tab_spacing = 30
    for label, is_active in tabs:
        text_color = COLOR_PALETTE["primary"] if is_active else COLOR_PALETTE["textSecondary"]
        draw.text((tab_x, tab_y), label, fill=text_color, font=font_reg)
        text_width = font_reg.getsize(label)[0]
        if is_active:
            # Bottom border line
            draw.line(
                (
                    tab_x,
                    tab_y + font_reg.getsize(label)[1] + 4,
                    tab_x + text_width,
                    tab_y + font_reg.getsize(label)[1] + 4,
                ),
                fill=COLOR_PALETTE["primary"],
                width=2,
            )
        tab_x += text_width + tab_spacing

    # Table header row
    table_y0 = tab_y + 40
    table_header_height = 40
    # Draw header background
    draw.rectangle(
        (main_x0, table_y0, main_x1, table_y0 + table_header_height),
        fill="#F5F5F5",
    )

    current_x = main_x0
    for label, col_width_ratio in TABLE_HEADERS:
        col_width = int((main_x1 - main_x0) * col_width_ratio)
        draw.text(
            (current_x + 10, table_y0 + 10),
            label,
            fill=COLOR_PALETTE["textSecondary"],
            font=font_bold,
        )
        current_x += col_width

    # Empty state message
    empty_message = "No tasks found for OPEN status."
    empty_text_w, empty_text_h = font_reg.getsize(empty_message)
    empty_y = table_y0 + table_header_height + 80
    empty_x = main_x0 + ((main_x1 - main_x0) - empty_text_w) // 2
    draw.text((empty_x, empty_y), empty_message, fill=COLOR_PALETTE["textSecondary"], font=font_reg)


def generate_image(path: str):
    font_reg = load_font(14)
    font_bold = load_font(20)
    font_small = load_font(12)

    img = Image.new("RGB", (WIDTH, HEIGHT), COLOR_PALETTE["background"])
    draw = ImageDraw.Draw(img)

    # Draw components
    draw_header(draw, font_bold, font_small)
    draw_sidebar(draw, font_reg)
    draw_main_content(draw, font_bold, font_reg)

    # Save image
    img.save(path)
    print(f"Image saved to {path}")


if __name__ == "__main__":
    output_path = os.environ.get("OUTPUT_IMAGE", "task_management_ui.png")
    generate_image(output_path)