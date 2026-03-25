from rgb_color import RGB_pixel
from PIL import Image

class sprite:
    def __init__(self, width: int, height: int, defaultColor: RGB_pixel = RGB_pixel(0,0,0,0), name: str = "sprite") -> None:
        self.__height = height
        self.__width = width
        self.defaultClr = defaultColor
        self.name = name

        self.__block_height = self.__height // 2
        self.__image_data: list[list[RGB_pixel]] = []

        for y in range(height):
            self.__image_data.append([])
            for _ in range(width):
                self.__image_data[y].append(self.defaultClr) # type: ignore

    def __repr__(self) -> str:
        return self.name

    @classmethod
    def from_grid(cls, grid: list[list[RGB_pixel]], defaultColor: RGB_pixel = RGB_pixel(0,0,0,0)):
        obj = cls(
            len(grid[0]),
            len(grid),
            defaultColor
        )
        obj.__image_data = grid
        return obj
    
    @classmethod
    def from_raster(cls, path: str, defaultColor: RGB_pixel = RGB_pixel(0,0,0,0)):
        im = Image.open(path).convert('RGBA')
        px = im.load()

        grid:list[list[RGB_pixel]] = []

        for y in range(im.height):
            grid.append([])
            for x in range(im.width):
                pixel = im.getpixel((x, y))
                grid[y].append(RGB_pixel.from255(*pixel)) # type: ignore

        obj = cls(
            len(grid[0]),
            len(grid),
            defaultColor
        )
        obj.__image_data = grid

        return obj
    
    @classmethod
    def from_pil_image(cls, image: Image.Image, defaultColor: RGB_pixel = RGB_pixel(0,0,0,0)):
        grid:list[list[RGB_pixel]] = []
        for y in range(image.height):
            grid.append([])
            for x in range(image.width):
                pixel = image.getpixel((x, y))
                grid[y].append(RGB_pixel.from255(*pixel)) # type: ignore

        obj = cls(
            len(grid[0]),
            len(grid),
            defaultColor
        )
        obj.__image_data = grid

        return obj

    def set_color(self, x: int, y: int, color: RGB_pixel):
        self.__image_data[y][x] = color

    @property
    def image_data(self):
        return self.__image_data

    @property
    def height(self):
        return self.__height

    @property
    def width(self):
        return self.__width

    @property
    def block_height(self):
        return self.__block_height

