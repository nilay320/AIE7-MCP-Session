from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
from dice_roller import DiceRoller
import math
import cmath
import qrcode
import io
import base64

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

@mcp.tool()
def scientific_calculator(expression: str) -> str:
    """
    Evaluate mathematical expressions using a scientific calculator.

    Supports:
    - Basic arithmetic: +, -, *, /, //, %, **
    - Scientific functions: sin, cos, tan, asin, acos, atan, sinh, cosh, tanh
    - Logarithmic functions: log, log10, log2
    - Exponential functions: exp, sqrt
    - Constants: pi, e, tau
    - Complex numbers: 1+2j, complex operations
    - Trigonometric functions work with radians by default
    - Use degrees(x) to convert radians to degrees, radians(x) to convert degrees to radians
    """
    try:
        safe_namespace = {
            # math
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "asin": math.asin, "acos": math.acos, "atan": math.atan,
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "log": math.log, "log10": math.log10, "log2": math.log2,
            "exp": math.exp, "sqrt": math.sqrt,
            "degrees": math.degrees, "radians": math.radians,
            "pi": math.pi, "e": math.e, "tau": math.tau,

            # cmath for complex support
            "csin": cmath.sin, "ccos": cmath.cos, "ctan": cmath.tan,
            "csqrt": cmath.sqrt, "clog": cmath.log, "clog10": cmath.log10,
            "phase": cmath.phase, "polar": cmath.polar, "rect": cmath.rect,
            "complex": complex,
        }

        result = eval(expression, {"__builtins__": {}}, safe_namespace)
        return str(result)
    except Exception as exc:
        return f"Error evaluating expression: {exc}"


@mcp.tool()
def generate_qr_code(data: str, error_correction: str = "M", border: int = 4, box_size: int = 10) -> str:
    """
    Generate a QR code for the given data.

    Args:
        data: The text or URL to encode in the QR code
        error_correction: Error correction level - "L" (Low ~7%), "M" (Medium ~15%), "Q" (Quartile ~25%), "H" (High ~30%)
        border: Size of the border (minimum is 4)
        box_size: Size of each box in pixels (default 10)

    Returns:
        Base64 data URL for the PNG image of the QR code
    """
    try:
        levels = {
            "L": qrcode.constants.ERROR_CORRECT_L,
            "M": qrcode.constants.ERROR_CORRECT_M,
            "Q": qrcode.constants.ERROR_CORRECT_Q,
            "H": qrcode.constants.ERROR_CORRECT_H,
        }
        if error_correction not in levels:
            return "Error: Invalid error correction level. Use L, M, Q, or H"

        qr = qrcode.QRCode(
            version=1,
            error_correction=levels[error_correction],
            box_size=box_size,
            border=max(4, border),
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode()
        return f"data:image/png;base64,{b64}"
    except Exception as exc:
        return f"Error generating QR: {exc}"

if __name__ == "__main__":
    mcp.run(transport="stdio")