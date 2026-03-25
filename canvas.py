from constants import ESC, BLOCK
from sprite import sprite
from rgb_color import RGB_pixel
import sys

class blit:
    def __init__(self, other: sprite, x: int, y: int) -> None:
        self.other:sprite = other
        self.x: int = x
        self.y: int = y

    def __str__(self) -> str:
        return f"blit at: {self.x}, {self.y}"
    
    def __repr__(self) -> str:
        return f"blit: {self.x}, {self.y}, {self.other}"

class canvas(sprite):
    def __init__(self, width: int, height: int, defaultColor: RGB_pixel = RGB_pixel(0, 0, 0, 1), name: str = "canvas") -> None:
        if height % 2 != 0: raise ValueError("The height of a canvas must be even") from None
        if defaultColor.alpha != 1: raise ValueError("The default color of a canvas must have alpha set to 1") from None
        self.__blits:list[blit] = []
        self.__image_data:list[list[RGB_pixel]] = []
        
        for y in range(height):
            self.__image_data.append([])
            for _ in range(width):
                self.__image_data[y].append(defaultColor)
        
        super().__init__(width, height, defaultColor, name)
    
    def asString(self):
        # Base grid reference (no copy)
        base = self.image_data

        # Prepare composed grid as list of rows (shallow copy)
        composed: list[list[RGB_pixel]] = [row[:] for row in base]

        # Apply blits safely
        for bl in self.__blits:
            blit_grid = bl.other.image_data
            blit_height = bl.other.height
            blit_width = bl.other.width

            blit_x = bl.y
            blit_y = bl.x

            # Stop processing rows once they are below the bottom
            for y in range(blit_height):
                target_y = blit_x + y
                if target_y >= self.height:
                    break  # no need to process further rows
                if target_y < 0:
                    continue  # skip negative rows

                row_src = blit_grid[y]
                row_dst = composed[target_y]

                for x in range(blit_width):
                    target_x = blit_y + x
                    if target_x < 0 or target_x >= self.width:
                        continue  # skip out-of-bounds columns

                    c = row_src[x]
                    row_dst[target_x] = row_dst[target_x].alpha_blend(c)

        # Render
        out = []

        for y in range(0, self.height, 2):
            prevTop = -3
            prevBot = -3
            if y + 1 >= self.height:
                row_top = composed[y]
                row_bot = [self.defaultClr] * self.width
            else:
                row_top = composed[y]
                row_bot = composed[y + 1]

            line = []
            for x in range(self.width):
                t = row_top[x]
                b = row_bot[x]

                top = t.as_ansi(True)
                bot = b.as_ansi(False)

                if top == prevTop and bot == prevBot:
                    line.append(BLOCK)
                elif top == prevTop:
                    line.append(f"{bot}{BLOCK}")
                elif bot == prevBot:
                    line.append(f"{top}{BLOCK}")
                else:
                    line.append(f"{top}{bot}{BLOCK}")

                prevTop = top
                prevBot = bot

            out.append("".join(line))

        return "\n".join(out) + "\x1b[39;49m\n"
    
    def clear_blits(self):
        self.__blits.clear()
    
    def draw(self, clear = True):
        """Draw the canvas at 0,0 and optionally clear blits"""
        sys.stdout.write(f"{ESC}?2026h")      # begin sync
        sys.stdout.write(f"{ESC}H")
        sys.stdout.write(self.asString())
        sys.stdout.write(f"{ESC}?2026l")      # end sync
        sys.stdout.flush()
        
        if clear: self.clear_blits()
        
    def blit(self, other: sprite, x: int, y: int):
        self.__blits.append(blit(other, x, y))

    

    @property
    def image_data(self):
        return self.__image_data
    
    @property
    def blits(self):
        return self.__blits

    @property
    def height(self):
        return super().height

    @property
    def width(self):
        return super().width

    @property
    def block_height(self):
        return self.__block_height