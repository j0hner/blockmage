from constants import ESC
class RGB_pixel:
    """Represents a 16-bit truecolor pixel"""
    def __init__(self, r: float, g: float, b: float, a: float = 1) -> None:
        if not ((1 >= r >= 0) and (1 >= g >= 0) and (1 >= b >= 0) and (1 >= a >= 0)):
            raise ValueError("Values must be between 0 and 1")
        
        self.red: float = r
        self.green: float = g
        self.blue: float = b
        self.alpha: float = a

    @classmethod
    def from255(cls, r: int, g: int, b: int, a: int = 255) -> "RGB_pixel":
        """Init the object using colors from 0 to 255"""
        if not ((255 >= r >= 0) and (255 >= g >= 0) and (255 >= b >= 0) and (255 >= a >= 0)):
            raise ValueError("Values must be between 0 and 255")

        return cls(r / 255, g / 255, b / 255, a / 255)
    
    def as_ansi(self, is_bg: bool) -> str:
        """Get the corresponding ANSI control sequence for this color"""
        colorType = 48 if is_bg else 38
        return f"{ESC}{colorType};2;{round(self.red * 255)};{round(self.green * 255)};{round(self.blue * 255)}m"
    
    def alpha_blend(self, base_color: "RGB_pixel") -> "RGB_pixel":
        """Alpha the provided pixel onto this one, returning a new pixel with alpha = 1"""
        
        outputRed = (base_color.red * base_color.alpha) + (self.red * (1.0 - self.alpha))
        outputGreen = (base_color.green * base_color.alpha) + (self.green * (1.0 - self.alpha))
        outputBlue = (base_color.blue * base_color.alpha) + (self.blue * (1.0 - self.alpha))

        return RGB_pixel(outputRed, outputGreen, outputBlue)
    
    def __str__(self) -> str:
        return f"({self.red * 255}, {self.green * 255}, {self.blue * 255}, {self.alpha * 255})"
    
    def __repr__(self) -> str:
        return str(self)
