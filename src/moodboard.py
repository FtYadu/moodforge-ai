import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from typing import List, Tuple

class MoodBoardComposer:
    def __init__(self, width: int = 3508, height: int = 2480): # A3 Landscape at 300 DPI
        self.width = width
        self.height = height
        self.bg_color = "#1A1A2E"
        self.accent_color = "#D4AF37"
        self.font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" # Fallback font

    def create_moodboard(self, images: List[str], title: str, palette: List[str], output_path: str):
        """
        Creates a mood board from a list of image paths.
        """
        # Create base canvas
        canvas = Image.new("RGB", (self.width, self.height), self.bg_color)
        draw = ImageDraw.Draw(canvas)

        # Layout configuration
        margin = 100
        header_height = 300
        footer_height = 200
        grid_width = self.width - (2 * margin)
        grid_height = self.height - header_height - footer_height - (2 * margin)
        
        # Draw Header
        self._draw_header(draw, title, margin, header_height)

        # Draw Grid (3x3)
        self._draw_grid(canvas, images, margin, header_height + margin, grid_width, grid_height)

        # Draw Footer (Palette)
        self._draw_footer(draw, palette, margin, self.height - footer_height, grid_width, footer_height)

        # Save
        canvas.save(output_path, "PDF", resolution=300)
        print(f"Mood board saved to {output_path}")
        
        # Save web preview
        web_preview_path = output_path.replace(".pdf", ".png")
        canvas.resize((1920, 1357)).save(web_preview_path)
        print(f"Web preview saved to {web_preview_path}")

    def _draw_header(self, draw: ImageDraw.ImageDraw, title: str, x: int, height: int):
        try:
            font = ImageFont.truetype(self.font_path, 120)
        except IOError:
            font = ImageFont.load_default()
            
        draw.text((x, 80), title.upper(), fill=self.accent_color, font=font)
        # Add logo placeholder
        draw.rectangle([self.width - x - 200, 50, self.width - x, 250], outline=self.accent_color, width=5)
        draw.text((self.width - x - 180, 130), "LOGO", fill=self.accent_color, font=font)

    def _draw_grid(self, canvas: Image.Image, images: List[str], x: int, y: int, w: int, h: int):
        gap = 40
        cell_w = (w - (2 * gap)) // 3
        cell_h = (h - (2 * gap)) // 3

        for i, img_path in enumerate(images[:9]):
            row = i // 3
            col = i % 3
            
            px = x + (col * (cell_w + gap))
            py = y + (row * (cell_h + gap))

            try:
                with Image.open(img_path) as img:
                    # Resize and crop to fill cell
                    img_ratio = img.width / img.height
                    cell_ratio = cell_w / cell_h
                    
                    if img_ratio > cell_ratio:
                        new_h = cell_h
                        new_w = int(new_h * img_ratio)
                    else:
                        new_w = cell_w
                        new_h = int(new_w / img_ratio)
                        
                    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    
                    # Center crop
                    left = (new_w - cell_w) / 2
                    top = (new_h - cell_h) / 2
                    img = img.crop((left, top, left + cell_w, top + cell_h))
                    
                    # Apply subtle color grading (warmth)
                    enhancer = ImageEnhance.Color(img)
                    img = enhancer.enhance(1.1)
                    
                    canvas.paste(img, (px, py))
            except Exception as e:
                print(f"Error processing image {img_path}: {e}")
                # Draw placeholder
                draw = ImageDraw.Draw(canvas)
                draw.rectangle([px, py, px+cell_w, py+cell_h], fill="#333333")

    def _draw_footer(self, draw: ImageDraw.ImageDraw, palette: List[str], x: int, y: int, w: int, h: int):
        # Draw palette swatches
        swatch_w = 200
        swatch_h = 100
        start_x = x
        
        for color in palette:
            draw.rectangle([start_x, y + 50, start_x + swatch_w, y + 50 + swatch_h], fill=color)
            start_x += swatch_w + 20

if __name__ == "__main__":
    # Test
    composer = MoodBoardComposer()
    # composer.create_moodboard([], "Test Board", ["#FF0000", "#00FF00", "#0000FF"], "test.pdf")
