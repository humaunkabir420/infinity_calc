import utils.session
import os
import sys
from kivymd.app import MDApp
from kivymd.uix.button import MDIconButton
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Rectangle
from kivy.config import Config
from kivy.animation import Animation
import math
from modules.calc_logic import evaluate_expression 

from kivy_garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
import numpy as np
import matplotlib.pyplot as plt


# Set minimum window size
Window.size = (400,550)
Window.minimum_width = 400
Window.minimum_height = 550
Config.set('graphics', 'resizable', False)
Config.write()

class CalculatorUI(BoxLayout):  
  history = []

  def on_button_press(self, button_text):
    """Handles button press events by appending valid input to the display."""
    display = self.ids.calc_display

    if display.text in ["Error", "Cannot divide by zero", "Invalid Syntax"]:
      display.text = ""  # Clear if there was an error

    if display.text == "0" and button_text not in ["sin", "cos", "tan", "log", "π", "e", "√", "exp", "mod", "^"]:
      display.text = ""  # Remove leading zero for numbers

    elif button_text in ["sin", "cos", "tan", "log", "√", "exp"]:
      display.text += f"{button_text}("
    elif button_text == "mod":
      display.text += "%"  # Convert `mod` to Python's `%`
    else:
      display.text += button_text

  def clear_display(self):
    """Clears the calculator display."""
    self.ids.calc_display.text = ""

  def calculate_result(self):
    """Uses external module to evaluate expressions."""
    try:
      expression = self.ids.calc_display.text
      result = evaluate_expression(expression)
      self.ids.calc_display.text = str(result)
      
      if result not in ["Error", "Cannot divide by zero", "Invalid Syntax"]:
        if 'No history available' in self.history:
          self.history.pop()
        self.history.append(f"{expression} = {result}")
    except Exception:
      self.ids.calc_display.text = "Error"
  
  def backspace(self):
      """Removes the last character from the display."""
      display = self.ids.calc_display
      if display.text:
        display.text = display.text[:-1]
      else:
        display.text = "0"
        
  def show_history(self):
    """Displays the history of calculations."""
    if not self.history:
      self.history.append("No history available")
      
    history_text = "\n".join(self.history[-10:]) 
    
    scroll = ScrollView()
    history_label = Label(text=history_text, size_hint_y=None, halign='left', valign='top')
    history_label.bind(size=lambda instance, value: setattr(instance, 'text_size', (value[0], None)))
    scroll.add_widget(history_label)
    
    layout = BoxLayout(orientation="vertical")
    layout.add_widget(scroll)
    close_button = Button(text="Close", size_hint_y=0.2, on_press= lambda x: popup.dismiss())
    layout.add_widget(close_button)
    
    popup = Popup(title="Calculation History", content=layout, size_hint=(0.8, 0.8))
    popup.open()

  def change_theme(self, mode):
    """Switches between light and dark mode."""
    
    if mode == 'light':
      # Update the display color
      self.ids.calc_display.foreground_color = (0, 0, 0, 1)  # Black text
      self.ids.calc_display.background_color = (1, 1, 1, 1)  # White background
  
      # Update label color
      self.ids.label.color = (0, 0, 0, 1)  # Black text for light mode
  
      # Change background color
      self.canvas.before.clear()
      with self.canvas.before:
        Color(1, 1, 1, 1)  # White Background
        Rectangle(pos=self.pos, size=self.size)
  
      # Change button colors (EXCLUDING C, =, BACKSPACE, SCIENTIFIC, GRAPH)
      for btn in self.walk():
        if isinstance(btn, Button):
          if btn.text in ["C", "="]:  # Keep special buttons same
            continue
          btn.background_color = (0.9, 0.9, 0.9, 1)  # Light gray buttons
          btn.color = (0, 0, 0, 1)  # Black text
        elif isinstance(btn, MDIconButton):
          if btn.icon in ["function", "chart-line", "backspace"]:  # Exclude backspace button
            continue
          btn.md_bg_color = (0.9, 0.9, 0.9, 1)
          btn.icon_color = (0, 0, 0, 1)
  
    elif mode == 'dark':
      # Update the display color
      self.ids.calc_display.foreground_color = (1, 1, 1, 1)  # White text
      self.ids.calc_display.background_color = (0.5, 0.5, 0.5, 1)  # Dark background
  
      # Update label color
      self.ids.label.color = (1, 1, 1, 1)  # White text for dark mode
  
      # Change background color
      self.canvas.before.clear()
      with self.canvas.before:
        Color(0.162, 0.187, 0.207, 1)  # Dark Background
        Rectangle(pos=self.pos, size=self.size)
  
      # Change button colors (EXCLUDING C, =, BACKSPACE, SCIENTIFIC, GRAPH)
      for btn in self.walk():
        if isinstance(btn, Button):
          if btn.text in ["C", "="]:  # Keep special buttons same
            continue
          btn.background_color = (0.2, 0.2, 0.2, 1)  # Dark gray buttons
          btn.color = (1, 1, 1, 1)  # White text
        elif isinstance(btn, MDIconButton):
          if btn.icon in ["function", "chart-line", "backspace"]:  # Exclude backspace button
            continue
          btn.md_bg_color = (0.2, 0.2, 0.2, 1)
          btn.icon_color = (1, 1, 1, 1)

  def switch_to_scientific(self):
    """Switches to Scientific Mode without breaking UI."""
    
    self.current_mode = "scientific"
    
      # Slide Basic Mode out to the left
    anim_out = Animation(x=-self.width, opacity=0, duration=0.3, t='out_quad')
    self.ids.basic_mode.disabled = True
    anim_out.start(self.ids.basic_mode)

    def hide_basic(*args):
      self.ids.basic_mode.size_hint_y = None  # Remove from layout rendering
      self.ids.basic_mode.height = 0  # Fully hide it

      # Expand and show Scientific Mode
      self.ids.scientific_mode.size_hint_y = 1
      self.ids.scientific_mode.height = self.ids.mode_switcher.height
      self.ids.scientific_mode.disabled = False
      self.ids.scientific_mode.opacity = 1  # Make it visible
      self.ids.scientific_mode.x = self.width  # Start from right

      # Slide Scientific Mode in
      anim_in = Animation(x=0, duration=0.3, t='out_quad')
      anim_in.start(self.ids.scientific_mode)

    anim_out.bind(on_complete=hide_basic)
  
  def switch_to_basic(self):
    """Switches back to Basic Mode from Scientific or Graph Mode properly."""
    
    # Slide Scientific & Graph Mode out to the right
    anim_out1 = Animation(x=self.width, opacity=0, duration=0.3, t='out_quad')
    self.ids.scientific_mode.disabled = True
    anim_out1.start(self.ids.scientific_mode)

    anim_out2 = Animation(x=self.width, opacity=0, duration=0.3, t='out_quad')
    self.ids.graph_mode.disabled = True
    anim_out2.start(self.ids.graph_mode)

    def restore_basic(*args):
      # Hide Scientific Mode completely
      self.ids.scientific_mode.size_hint_y = None
      self.ids.scientific_mode.height = 0
      self.ids.scientific_mode.opacity = 0
      self.ids.scientific_mode.disabled = True
      
      # Hide Graph Mode completely
      self.ids.graph_mode.size_hint_y = None
      self.ids.graph_mode.height = 0
      self.ids.graph_mode.opacity = 0
      self.ids.graph_mode.disabled = True

      # Restore Basic Mode settings
      self.ids.basic_mode.size_hint_y = 1
      self.ids.basic_mode.height = self.ids.mode_switcher.height
      self.ids.basic_mode.disabled = False
      self.ids.basic_mode.opacity = 1
      self.ids.basic_mode.x = -self.width  # Start from left

      # Slide Basic Mode in smoothly
      anim_in = Animation(x=0, duration=0.3, t='out_quad')
      anim_in.start(self.ids.basic_mode)

    # Bind animation completion to restore Basic Mode
    anim_out1.bind(on_complete=restore_basic)
    anim_out2.bind(on_complete=restore_basic)


  
  def switch_to_graphing(self):
    """Switches to Graph Mode with animation and hides other modes."""
  
    # Slide out Basic & Scientific Modes
    anim_out1 = Animation(x=-self.width, opacity=0, duration=0.3, t='out_quad')
    self.ids.basic_mode.disabled = True
    anim_out1.start(self.ids.basic_mode)

    anim_out2 = Animation(x=self.width, opacity=0, duration=0.3, t='out_quad')
    self.ids.scientific_mode.disabled = True
    anim_out2.start(self.ids.scientific_mode)

    def show_graph(*args):
      self.ids.basic_mode.size_hint_y = None
      self.ids.basic_mode.height = 0
      self.ids.scientific_mode.size_hint_y = None
      self.ids.scientific_mode.height = 0

      # Show Graph Mode
      self.ids.graph_mode.size_hint_y = 1
      self.ids.graph_mode.height = self.ids.mode_switcher.height
      self.ids.graph_mode.disabled = False
      self.ids.graph_mode.opacity = 1
      self.ids.graph_mode.x = self.width  # Start from right

      # Animate Graph Mode appearing
      anim_in = Animation(x=0, duration=0.3, t='out_quad')
      anim_in.start(self.ids.graph_mode)

    anim_out2.bind(on_complete=show_graph)
    
  def plot_graph(self, expression):
    """Plots the user-defined mathematical function safely."""
    try:
      # Convert mathematical symbols
      expression = expression.replace("^", "**")  # Convert ^ to **
      
      # Define x range
      x = np.linspace(-10, 10, 400)

      # Ensure safe function execution
      safe_dict = {
        "x": x,
        "np": np,
        "math": math,
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "log": np.log,  # Natural log (ln)
        "sqrt": np.sqrt,
        "exp": np.exp,
        "abs": np.abs,  # Absolute value function
      }
      
      try:
        y = eval(expression, {"__builtins__": {}}, safe_dict)
      except Exception as e:
        self.ids.calc_display.text = "Invalid Function"
        print("Graphing Error:", e)
        return

      # Check for undefined values (e.g., tan(x) at pi/2)
      y = np.nan_to_num(y, nan=np.nan, posinf=np.nan, neginf=np.nan)

      # Clear previous graph
      self.ids.graph_area.clear_widgets()

      # Create the plot
      fig, ax = plt.subplots()
      ax.plot(x, y, label=expression, color="cyan")
      ax.axhline(y=0, color='gray', linewidth=1)  # X-axis
      ax.axvline(x=0, color='gray', linewidth=1)  # Y-axis
      ax.grid(True, linestyle='--', linewidth=0.5)
      ax.legend()

      # Add the plot to Kivy UI
      self.ids.graph_area.add_widget(FigureCanvasKivyAgg(fig))

    except Exception as e:
      self.ids.calc_display.text = "Graph Error"
      print("Graphing Error:", e)

class CalculatorApp(MDApp):
  def build(self):
    self.theme_cls.theme_style = "Dark"
    self.theme_cls.primary_palette = "Blue"
    # Get the correct path for main.kv in the .exe
    kv_path = os.path.join(os.path.dirname(__file__), "ui", "main.kv")
    
    if not os.path.exists(kv_path):
      # If running as an .exe, the path is different
      kv_path = os.path.join(os.path.dirname(sys.executable), "ui", "main.kv")
    Builder.load_file(kv_path)  # Load it manually
    return CalculatorUI()  # Return UI

if __name__ == "__main__":
  CalculatorApp().run()
