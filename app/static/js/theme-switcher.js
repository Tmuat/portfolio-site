/**
 * Theme Switcher Controller
 *
 * Manages theme switching between 'minimal', 'modern', and 'tech' variations.
 * Also manages color scheme (light/dark mode) for the minimal theme.
 * Uses localStorage for persistence and applies theme-specific CSS classes to body.
 *
 * Usage:
 *   ThemeSwitcher.setTheme('modern');
 *   const currentTheme = ThemeSwitcher.getTheme();
 *   ThemeSwitcher.setScheme('dark');
 *   const currentScheme = ThemeSwitcher.getScheme();
 *   ThemeSwitcher.toggleScheme(); // Switch between light and dark
 *   ThemeSwitcher.init(); // Called automatically on DOMContentLoaded
 */

const ThemeSwitcher = (function () {
  // Private variables - Theme
  const STORAGE_KEY = "portfolio-theme";
  const DEFAULT_THEME = "minimal";
  const VALID_THEMES = ["minimal", "modern", "tech"];
  const THEME_CLASS_PREFIX = "theme-";

  // Private variables - Scheme (light/dark mode)
  const SCHEME_STORAGE_KEY = "portfolio-scheme";
  const DEFAULT_SCHEME = "light";
  const VALID_SCHEMES = ["light", "dark"];
  const SCHEME_CLASS_PREFIX = ""; // Empty prefix so 'dark' becomes just '.dark' for Tailwind compatibility

  // Shared
  const TRANSITION_DURATION = 300; // milliseconds

  let currentTheme = DEFAULT_THEME;
  let currentScheme = DEFAULT_SCHEME;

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
   * Validate if a scheme name is valid
   * @param {string} scheme - Scheme name to validate
   * @returns {boolean} True if scheme is valid
   */
  function isValidScheme(scheme) {
    return VALID_SCHEMES.includes(scheme);
  }

  /**
   * Detect system color scheme preference
   * @returns {string} 'dark' if system prefers dark, 'light' otherwise
   */
  function detectSystemScheme() {
    if (
      window.matchMedia &&
      window.matchMedia("(prefers-color-scheme: dark)").matches
    ) {
      return "dark";
    }
    return "light";
  }

  /**
   * Load scheme preference from localStorage
   * Falls back to system preference, then default if not set or invalid
   * @returns {string} The loaded scheme name
   */
  function loadSchemeFromStorage() {
    try {
      const storedScheme = localStorage.getItem(SCHEME_STORAGE_KEY);
      if (storedScheme && isValidScheme(storedScheme)) {
        return storedScheme;
      }
      // If no stored preference, detect system preference
      return detectSystemScheme();
    } catch (error) {
      // localStorage might be disabled or unavailable
      console.warn("Could not access localStorage:", error);
      return detectSystemScheme();
    }
  }

  /**
   * Save scheme preference to localStorage
   * @param {string} scheme - Scheme name to save
   */
  function saveSchemeToStorage(scheme) {
    try {
      localStorage.setItem(SCHEME_STORAGE_KEY, scheme);
    } catch (error) {
      // localStorage might be disabled or full
      console.warn("Could not save scheme to localStorage:", error);
    }
  }

  /**
   * Remove all scheme classes from body element
   */
  function removeAllSchemeClasses() {
    VALID_SCHEMES.forEach((scheme) => {
      document.body.classList.remove(SCHEME_CLASS_PREFIX + scheme);
    });
  }

  /**
   * Apply scheme class to body element
   * @param {string} scheme - Scheme name to apply
   */
  function applySchemeClass(scheme) {
    removeAllSchemeClasses();
    document.body.classList.add(SCHEME_CLASS_PREFIX + scheme);
    // Store as data attribute for CSS selectors
    document.body.setAttribute("data-scheme", scheme);
  }

  /**
   * Update scheme toggle UI to reflect active scheme
   * Looks for elements with data-scheme-toggle attribute
   */
  function updateSchemeToggleUI() {
    const toggleButtons = document.querySelectorAll("[data-scheme-toggle]");

    toggleButtons.forEach((button) => {
      const buttonScheme = button.getAttribute("data-scheme-toggle");

      if (buttonScheme === currentScheme) {
        button.classList.add("active");
        button.setAttribute("aria-pressed", "true");
      } else {
        button.classList.remove("active");
        button.setAttribute("aria-pressed", "false");
      }
    });
  }

  /**
   * Dispatch custom event when scheme changes
   * Other components can listen to this event: document.addEventListener('schemeChange', handler)
   * @param {string} newScheme - The new scheme that was applied
   * @param {string} oldScheme - The previous scheme
   */
  function dispatchSchemeChangeEvent(newScheme, oldScheme) {
    const event = new CustomEvent("schemeChange", {
      detail: { scheme: newScheme, previousScheme: oldScheme },
    });
    document.dispatchEvent(event);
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
   * Set up event listeners for theme and scheme toggle buttons
   */
  function setupEventListeners() {
    // Listen for clicks on any element with data-theme-toggle attribute
    document.addEventListener("click", (event) => {
      const themeButton = event.target.closest("[data-theme-toggle]");
      if (themeButton) {
        const theme = themeButton.getAttribute("data-theme-toggle");
        if (isValidTheme(theme)) {
          setTheme(theme);
        }
        return;
      }

      // Listen for clicks on any element with data-scheme-toggle attribute
      const schemeButton = event.target.closest("[data-scheme-toggle]");
      if (schemeButton) {
        const scheme = schemeButton.getAttribute("data-scheme-toggle");
        if (scheme === "toggle") {
          toggleScheme();
        } else if (isValidScheme(scheme)) {
          setScheme(scheme);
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
   * Set the active color scheme
   * @param {string} scheme - Scheme name ('light' or 'dark')
   * @param {boolean} skipTransition - Skip fade transition effect
   * @returns {boolean} True if scheme was set successfully
   */
  function setScheme(scheme, skipTransition = false) {
    if (!isValidScheme(scheme)) {
      console.error(
        `Invalid scheme: ${scheme}. Valid schemes are:`,
        VALID_SCHEMES
      );
      return false;
    }

    const oldScheme = currentScheme;

    // Don't do anything if scheme is already active
    if (scheme === currentScheme) {
      return true;
    }

    currentScheme = scheme;

    // Apply visual changes
    if (!skipTransition) {
      addTransitionEffect();
    }
    applySchemeClass(scheme);
    updateSchemeToggleUI();

    // Persist to storage
    saveSchemeToStorage(scheme);

    // Notify other components
    dispatchSchemeChangeEvent(scheme, oldScheme);

    // Log for debugging
    console.log(`Color scheme changed: ${oldScheme} → ${scheme}`);

    return true;
  }

  /**
   * Get the currently active color scheme
   * @returns {string} Current scheme name
   */
  function getScheme() {
    return currentScheme;
  }

  /**
   * Toggle between light and dark schemes
   * @param {boolean} skipTransition - Skip fade transition effect
   * @returns {string} The new scheme after toggling
   */
  function toggleScheme(skipTransition = false) {
    const newScheme = currentScheme === "light" ? "dark" : "light";
    setScheme(newScheme, skipTransition);
    return newScheme;
  }

  /**
   * Get list of all available color schemes
   * @returns {string[]} Array of valid scheme names
   */
  function getAvailableSchemes() {
    return [...VALID_SCHEMES];
  }

  /**
   * Initialize theme switcher and color scheme
   * Loads saved theme and scheme, sets up UI
   */
  function init() {
    // Force minimal theme for MVP - remove this block to restore theme switching
    // Original code: const savedTheme = loadThemeFromStorage(); currentTheme = savedTheme;
    currentTheme = "minimal";
    saveThemeToStorage("minimal");

    // Load scheme from storage (keep light/dark toggle functional)
    const savedScheme = loadSchemeFromStorage();
    currentScheme = savedScheme;

    // Apply theme and scheme immediately (no transition on initial load)
    applyThemeClass(currentTheme);
    applySchemeClass(currentScheme);
    updateToggleUI();
    updateSchemeToggleUI();

    // Set up event listeners
    setupEventListeners();

    console.log(
      `Theme switcher initialized with theme: ${currentTheme}, scheme: ${currentScheme}`
    );
  }

  // Public API
  return {
    init,
    setTheme,
    getTheme,
    getAvailableThemes,
    setScheme,
    getScheme,
    toggleScheme,
    getAvailableSchemes,
  };
})();

// Auto-initialize on DOM ready
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => ThemeSwitcher.init());
} else {
  // DOM already loaded
  ThemeSwitcher.init();
}
