/**
 * Theme Switcher Controller
 *
 * Manages theme switching between 'minimal', 'modern', and 'tech' variations.
 * Uses localStorage for persistence and applies theme-specific CSS classes to body.
 *
 * Usage:
 *   ThemeSwitcher.setTheme('modern');
 *   const currentTheme = ThemeSwitcher.getTheme();
 *   ThemeSwitcher.init(); // Called automatically on DOMContentLoaded
 */

const ThemeSwitcher = (function () {
  // Private variables
  const STORAGE_KEY = "portfolio-theme";
  const DEFAULT_THEME = "minimal";
  const VALID_THEMES = ["minimal", "modern", "tech"];
  const THEME_CLASS_PREFIX = "theme-";
  const TRANSITION_DURATION = 300; // milliseconds

  let currentTheme = DEFAULT_THEME;

  /**
   * Validate if a theme name is valid
   * @param {string} theme - Theme name to validate
   * @returns {boolean} True if theme is valid
   */
  function isValidTheme(theme) {
    return VALID_THEMES.includes(theme);
  }

  /**
   * Load theme preference from localStorage
   * Falls back to default if not set or invalid
   * @returns {string} The loaded theme name
   */
  function loadThemeFromStorage() {
    try {
      const storedTheme = localStorage.getItem(STORAGE_KEY);
      if (storedTheme && isValidTheme(storedTheme)) {
        return storedTheme;
      }
    } catch (error) {
      // localStorage might be disabled or unavailable
      console.warn("Could not access localStorage:", error);
    }
    return DEFAULT_THEME;
  }

  /**
   * Save theme preference to localStorage
   * @param {string} theme - Theme name to save
   */
  function saveThemeToStorage(theme) {
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (error) {
      // localStorage might be disabled or full
      console.warn("Could not save theme to localStorage:", error);
    }
  }

  /**
   * Remove all theme classes from body element
   */
  function removeAllThemeClasses() {
    VALID_THEMES.forEach((theme) => {
      document.body.classList.remove(THEME_CLASS_PREFIX + theme);
    });
  }

  /**
   * Apply theme class to body element
   * @param {string} theme - Theme name to apply
   */
  function applyThemeClass(theme) {
    removeAllThemeClasses();
    document.body.classList.add(THEME_CLASS_PREFIX + theme);
    // Store as data attribute for CSS selectors
    document.body.setAttribute("data-theme", theme);
  }

  /**
   * Add fade transition effect during theme switch
   */
  function addTransitionEffect() {
    document.body.style.transition = `opacity ${TRANSITION_DURATION}ms ease-in-out`;
    document.body.style.opacity = "0.95";

    setTimeout(() => {
      document.body.style.opacity = "1";
      // Clean up transition after animation
      setTimeout(() => {
        document.body.style.transition = "";
      }, TRANSITION_DURATION);
    }, 50);
  }

  /**
   * Update theme toggle UI to reflect active theme
   * Looks for elements with data-theme-toggle attribute
   */
  function updateToggleUI() {
    const toggleButtons = document.querySelectorAll("[data-theme-toggle]");

    toggleButtons.forEach((button) => {
      const buttonTheme = button.getAttribute("data-theme-toggle");

      if (buttonTheme === currentTheme) {
        button.classList.add("active");
        button.setAttribute("aria-pressed", "true");
      } else {
        button.classList.remove("active");
        button.setAttribute("aria-pressed", "false");
      }
    });
  }

  /**
   * Dispatch custom event when theme changes
   * Other components can listen to this event: document.addEventListener('themeChange', handler)
   * @param {string} newTheme - The new theme that was applied
   * @param {string} oldTheme - The previous theme
   */
  function dispatchThemeChangeEvent(newTheme, oldTheme) {
    const event = new CustomEvent("themeChange", {
      detail: { theme: newTheme, previousTheme: oldTheme },
    });
    document.dispatchEvent(event);
  }

  /**
   * Set up event listeners for theme toggle buttons
   */
  function setupEventListeners() {
    // Listen for clicks on any element with data-theme-toggle attribute
    document.addEventListener("click", (event) => {
      const toggleButton = event.target.closest("[data-theme-toggle]");
      if (toggleButton) {
        const theme = toggleButton.getAttribute("data-theme-toggle");
        if (isValidTheme(theme)) {
          setTheme(theme);
        }
      }
    });
  }

  /**
   * Set the active theme
   * @param {string} theme - Theme name ('minimal', 'modern', or 'tech')
   * @param {boolean} skipTransition - Skip fade transition effect
   * @returns {boolean} True if theme was set successfully
   */
  function setTheme(theme, skipTransition = false) {
    if (!isValidTheme(theme)) {
      console.error(`Invalid theme: ${theme}. Valid themes are:`, VALID_THEMES);
      return false;
    }

    const oldTheme = currentTheme;

    // Don't do anything if theme is already active
    if (theme === currentTheme) {
      return true;
    }

    currentTheme = theme;

    // Apply visual changes
    if (!skipTransition) {
      addTransitionEffect();
    }
    applyThemeClass(theme);
    updateToggleUI();

    // Persist to storage
    saveThemeToStorage(theme);

    // Notify other components
    dispatchThemeChangeEvent(theme, oldTheme);

    // Log for debugging
    console.log(`Theme changed: ${oldTheme} → ${theme}`);

    return true;
  }

  /**
   * Get the currently active theme
   * @returns {string} Current theme name
   */
  function getTheme() {
    return currentTheme;
  }

  /**
   * Get list of all available themes
   * @returns {string[]} Array of valid theme names
   */
  function getAvailableThemes() {
    return [...VALID_THEMES];
  }

  /**
   * Initialize theme switcher
   * Loads saved theme and sets up UI
   */
  function init() {
    // Load theme from storage
    const savedTheme = loadThemeFromStorage();
    currentTheme = savedTheme;

    // Apply theme immediately (no transition on initial load)
    applyThemeClass(currentTheme);
    updateToggleUI();

    // Set up event listeners
    setupEventListeners();

    console.log(`Theme switcher initialized with theme: ${currentTheme}`);
  }

  // Public API
  return {
    init,
    setTheme,
    getTheme,
    getAvailableThemes,
  };
})();

// Auto-initialize on DOM ready
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => ThemeSwitcher.init());
} else {
  // DOM already loaded
  ThemeSwitcher.init();
}
