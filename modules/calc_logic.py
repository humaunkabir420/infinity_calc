import math
import re  # Import regex

def evaluate_expression(expression):
  """Safely evaluates mathematical expressions, including scientific functions with limited decimal places."""
  try:
    # Replace power operator and modulo
    expression = expression.replace("^", "**")
    expression = expression.replace("mod", "%")

    # Convert trigonometric functions correctly
    def convert_trig(match):
      """Converts trigonometric functions to their proper math equivalents."""
      func, value = match.groups()
      return f"math.{func}(math.radians({value}))"

    expression = re.sub(r"(sin|cos|tan)\(([^)]+)\)", convert_trig, expression)

    # Convert other math functions
    expression = expression.replace("log(", "math.log10(")
    expression = expression.replace("√(", "math.sqrt(")
    expression = expression.replace("exp(", "math.exp(")

    # Evaluate the expression safely
    result = eval(expression, {"math": math})

    # Limit decimal places to 4 and remove unnecessary `.0`
    if isinstance(result, float):
      result = round(result, 4)
      return str(int(result)) if result.is_integer() else str(result)
    return str(result)

  except ZeroDivisionError:
    return "Cannot divide by zero"
  except (SyntaxError, NameError):
    return "Invalid Syntax"
  except Exception:
    return "Error"
