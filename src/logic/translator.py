import json
import os

class Translator:
    """
    Handles localization by loading JSON files from assets/locales.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Translator, cls).__new__(cls)
            cls._instance.current_lang = "es" # Default
            cls._instance.translations = {}
            cls._instance.load_translations()
        return cls._instance

    def load_translations(self):
        file_path = os.path.join("assets", "locales", f"{self.current_lang}.json")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                self.translations = json.load(f)
        except Exception as e:
            print(f"Error loading translations: {e}")
            self.translations = {}

    def set_language(self, lang):
        if lang != self.current_lang:
            self.current_lang = lang
            self.load_translations()

    def translate(self, key, default=None):
        return self.translations.get(key, default if default is not None else key)

# Helper function for easy access
def t(key, default=None):
    return Translator().translate(key, default)
