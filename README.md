<div align="center">
  <img src="logo.jpg" alt="HoloMat Logo" width="200"/>
  <h1>HoloMat Interface</h1>
  <p>A sleek, Pygame-based circular application launcher with capacitive touch support.</p>
</div>

---

## 📖 Overview
HoloMat is an interactive Home Screen application built with Pygame. It features a unique, circular UI layout where a central home button toggles the visibility of surrounding app icons. Designed with touch screens in mind, it provides smooth animations, audio feedback, and customizable touch mapping.

![Demo](startup.gif)

## ✨ Features
- **Circular Menu System**: Tap the central main circle to reveal or hide up to 8 surrounding app icons.
- **Smooth Animations**: Fluid transitions when expanding or collapsing the app menu.
- **Touch Screen Optimized**: Includes capacitive touch support with `map_coords(x,y)` for precise coordinate alignment.
- **Audio Feedback**: Distinct sounds for startup, toggling the menu, successful app launches, and errors.
- **Hover Effects**: Interactive scaling when hovering over app circles.

## 🚀 Getting Started

### Prerequisites
- **Python** 3.10 or higher
- **Pygame** `2.5.0`
- **python-dotenv** `1.0.0`

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/HoloMat.git
   cd HoloMat
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🎮 Usage
1. Run the main application (e.g., `python home_screen.py`).
2. **Toggle Apps**: Tap the **main home circle** in the center to reveal the apps.
3. **Launch Apps**: Tap any of the revealed **app circles** to open them.
4. **Exit**: Close the application window.

## 🛠️ Customization

### Adding a New App
1. Create a new folder inside the `apps/` directory named `app_<index>` (use the next available number).
2. Place your application logic in `app_<index>.py` within that folder.
3. Add a corresponding image in the resources folder (if applicable) named `app_<index>.jpg`.

### Changing Sounds
Replace the `.wav` files in the `audio/` directory with your own custom sound effects. Ensure the filenames match the ones used in the code.

### Layout Adjustments
To modify the position and layout of the app circles, edit the `create_circles()` function. The layout relies on polar coordinates relative to the center button.

## 🐛 Troubleshooting

| Issue | Solution |
| :--- | :--- |
| **App Fails to Launch** | Verify the folder and file structure inside `apps/`. Ensure `app_<index>.py` exists. |
| **Touch Input Misaligned** | Adjust the `map_coords()` function. Note: Some touch screens may have inverted or rotated axes out of the box. |
| **Audio Not Playing** | Ensure the `.wav` files are present in `audio/` and are properly formatted. |

## 🔮 Future Enhancements
- [ ] Add more customizable launch animations.
- [ ] Introduce advanced app preview animations before launch.
- [ ] Support multi-touch inputs for complex interactions.

## 📄 License
This project is open-source and free to use for personal or educational purposes.
