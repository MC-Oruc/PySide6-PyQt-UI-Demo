# MessageHub - Qt/PySide6 UI Demo

<!-- Screenshots Gallery -->
<p align="center">
  <img src="screenshots/screenshot1.png" alt="Main UI" width="22%" style="display:inline-block; margin-right:2px;"/>
  <img src="screenshots/screenshot2.png" alt="Theme Change" width="22%" style="display:inline-block; margin-right:2px;"/>
  <img src="screenshots/screenshot3.png" alt="Theme Change" width="22%" style="display:inline-block; margin-right:2px;"/>
  <img src="screenshots/screenshot4.png" alt="Settings Panel" width="22%" style="display:inline-block;"/>
</p>

<!-- 4 ekran görüntüsü üstte, birleşik halde gösterildi. -->

<!-- Demo GIF -->
<p align="center">
  <img src="screenshots/demo.gif" alt="MessageHub Demo" width="90%"/>
</p>

<!-- Demo gif görsellerin altına eklendi. -->

# MessageHub - Qt/PySide6 UI Demo

A modern, feature-rich user interface demonstration built with Qt/PySide6, showcasing advanced UI components, theming system, and responsive design patterns.

## 🎨 Features

### 🎯 Core UI Components
- **Modern Interface Design** - Clean, intuitive layout with professional styling
- **Multi-Theme Support** - 8 built-in themes including Dark, Light, macOS, Ubuntu, Neon, and more
- **Responsive Layout** - Adaptive design that works across different screen sizes
- **Animated Transitions** - Smooth frame switching with custom animations
- **Custom Widgets** - Purpose-built components for enhanced user experience

### 🎨 Available Themes
- **Default Theme** - Clean, professional light theme
- **Dark Theme** - Modern dark interface
- **Ubuntu Theme** - Ubuntu-inspired orange accent theme  
- **macOS Theme** - macOS-style design elements
- **Material Dark** - Material design dark variant
- **Neon Theme** - Futuristic neon-styled interface
- **AMOLED Theme** - Pure black theme optimized for OLED displays
- **Grey Theme** - Elegant grey color scheme

### 🔧 Advanced Components
- **Custom Hover Buttons** - Animated buttons with smooth color transitions
- **Multi-Select Lists** - Enhanced list widgets with multi-selection support
- **Photo Gallery Widget** - Drag-and-drop photo management component
- **Custom Text Editor** - Enhanced text input with additional functionality
- **Animated Sliders** - Custom sliders with hover effects and animations
- **Tabbed Interface** - Clean tabbed layout for content organization

## 📁 Project Structure

```
MessageHub/
├── css/                    # Theme stylesheets
│   ├── default.qss        # Default light theme
│   ├── dark_theme.qss     # Dark theme
│   ├── Ubuntu Tema.qss    # Ubuntu-inspired theme
│   ├── MacOS Tema.qss     # macOS-style theme
│   ├── Koyu Tema.qss      # Material dark theme
│   ├── Neon Tema.qss      # Neon-styled theme
│   ├── SuperAmoled Tema.qss # AMOLED black theme
│   └── Gri Tema.qss       # Grey theme
├── frames/                 # Main application frames
│   ├── account_management_frame.py
│   ├── bulk_message_frame.py
│   ├── fast_bulk_message_frame.py
│   ├── guide_frame.py
│   ├── number_collect_frame.py
│   ├── settings_frame.py
│   ├── sidebar.py
│   └── wp_bulk_message_frame.py
├── widgets/               # Custom UI widgets
│   ├── custom_text_edit.py
│   ├── hover_button.py
│   ├── hover_slider.py
│   ├── multi_select_list_widget.py
│   └── photo_gallery.py
├── svg/                   # SVG icons and graphics
└── MainUI.py             # Main application entry point
```

## 🚀 Getting Started

### Prerequisites
- Python 3.7+
- PySide6 or PyQt6

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/messagehub-ui-demo.git
   cd messagehub-ui-demo
   ```

2. **Install dependencies**
   ```bash
   pip install PySide6
   ```

3. **Run the application**
   ```bash
   python MainUI.py
   ```

## 🎮 Usage

### Theme Switching
Navigate to the Settings frame to explore different themes:
1. Launch the application
2. Click on "Settings" in the sidebar
3. Select a theme from the dropdown
4. Click "Set Default" to save your preference

### Exploring Components
- **Account Management** - Demonstrates form layouts and list management
- **Message Frames** - Showcases tabbed interfaces and media galleries
- **Contact Management** - Features multi-select lists and context menus
- **Settings** - Displays sliders, combo boxes, and synchronized controls

## 🛠️ Key Technical Features

### Custom Animation System
- Smooth frame transitions with easing curves
- Animated color changes for interactive elements
- Coordinated parallel animations

### Advanced Styling System
- QSS-based theming with extensive customization
- Consistent color schemes across all components
- Responsive design patterns

### Widget Architecture
- Modular widget design for reusability
- Signal-slot communication patterns
- Clean separation of concerns

## 🎨 Customization

### Adding New Themes
1. Create a new `.qss` file in the `css/` directory
2. Define your color scheme and styling rules
3. Add the theme to the settings dropdown

### Creating Custom Widgets
Follow the established patterns in the `widgets/` directory:
- Inherit from appropriate Qt base classes
- Implement hover effects and animations
- Use consistent styling approaches

## 📖 Code Examples

### Custom Hover Button
```python
from widgets.hover_button import HoverButton

button = HoverButton(
    text="Click Me",
    normal_color=(20, 150, 120),
    hover_color=(2, 81, 68),
    border_radius=8
)
```

### Multi-Select List Widget
```python
from widgets.multi_select_list_widget import MultiSelectListWidget

list_widget = MultiSelectListWidget(parent)
list_widget.addItems(["Item 1", "Item 2", "Item 3"])
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Guidelines
- Follow PEP 8 style guidelines
- Add comments for complex functionality
- Test UI changes across different themes
- Ensure responsive behavior

## 📄 License

This project is licensed under the [MIT + NO CLAUDE License (`MITNC-1.0`)](LICENSE). See the [LICENSE](LICENSE) file for details.

## 🎯 Demo Purpose

This project serves as a comprehensive demonstration of:
- Modern Qt/PySide6 UI development techniques
- Professional application architecture
- Advanced styling and theming capabilities
- Custom widget development
- Animation and interaction design

Perfect for developers looking to learn Qt/PySide6 or those seeking inspiration for their own UI projects.

## 📧 Contact

For questions or suggestions, please open an issue on GitHub.

---

*This is a UI demonstration project showcasing Qt/PySide6 capabilities. All functionality is simulated for demonstration purposes.*