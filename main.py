import json
from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button


# =========================
# ESTILO GLOBAL
# =========================
Window.clearcolor = (0.06, 0.07, 0.10, 1)

BG = (0.06, 0.07, 0.10, 1)
CARD = (0.12, 0.14, 0.20, 1)
ACCENT = (0.25, 0.65, 1.00, 1)
TEXT = (0.95, 0.96, 0.98, 1)
MUTED = (0.70, 0.75, 0.85, 1)

BACK_BTN = (0.30, 0.35, 0.45, 1)


def load_json():
    # menu.json debe estar en la MISMA carpeta que main.py
    with open("menu.json", "r", encoding="utf-8") as f:
        return json.load(f)


def title(text):
    return Label(
        text=text,
        size_hint_y=None,
        height=dp(48),
        font_size="22sp",
        bold=True,
        color=TEXT
    )


def subtitle(text):
    return Label(
        text=text,
        size_hint_y=None,
        height=dp(26),
        font_size="14sp",
        color=MUTED
    )


def pill_button(text, callback):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=dp(54),
        background_normal="",
        background_color=ACCENT,
        color=(0, 0, 0, 1),
        bold=True,
        font_size="16sp"
    )
    btn.bind(on_release=callback)
    return btn


def back_button(text, callback):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=dp(46),
        background_normal="",
        background_color=BACK_BTN,
        color=TEXT,
        bold=True,
        font_size="14sp"
    )
    btn.bind(on_release=callback)
    return btn


def category_button(text, callback):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=dp(56),
        background_normal="",
        background_color=CARD,
        color=TEXT,
        bold=True,
        font_size="16sp"
    )
    btn.bind(on_release=callback)
    return btn


def product_card(nombre, precio):
    # Contenedor principal
    container = BoxLayout(
        orientation="horizontal",
        size_hint_y=None,
        height=dp(58),
        padding=[dp(14), dp(10), dp(14), dp(10)],
        spacing=dp(10)
    )

    # Fondo tipo "card"
    bg = Button(
        background_normal="",
        background_color=CARD,
        disabled=True
    )

    # Contenido encima
    content = BoxLayout(orientation="horizontal", spacing=dp(10))

    name = Label(
        text=str(nombre),
        color=TEXT,
        halign="left",
        valign="middle"
    )
    name.bind(size=lambda inst, _: setattr(inst, "text_size", inst.size))

    price = Label(
        text=f"L {float(precio):.2f}",
        color=MUTED,
        size_hint=(None, 1),
        width=dp(120),
        halign="right",
        valign="middle"
    )
    price.bind(size=lambda inst, _: setattr(inst, "text_size", inst.size))

    content.add_widget(name)
    content.add_widget(price)

    container.add_widget(bg)
    container.add_widget(content)

    return container


# =========================
# PANTALLAS
# =========================
class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(orientation="vertical", padding=dp(22), spacing=dp(14))

        self.h1 = Label(
            text="Restaurante",
            font_size="30sp",
            bold=True,
            color=TEXT,
            size_hint_y=None,
            height=dp(60)
        )

        self.h2 = subtitle("Menú por categorías • Cargado desde JSON")

        root.add_widget(self.h1)
        root.add_widget(self.h2)
        root.add_widget(Label(size_hint_y=None, height=dp(20)))

        root.add_widget(pill_button("Ver menú", self.go_categories))

        root.add_widget(Label(size_hint=(1, 1)))
        root.add_widget(Label(text="Kivy • ScreenManager • JSON", color=MUTED, size_hint_y=None, height=dp(24)))

        self.add_widget(root)

    def on_pre_enter(self, *args):
        app = App.get_running_app()
        self.h1.text = f"🍽️ {app.restaurant_name}"

    def go_categories(self, *args):
        self.manager.current = "categories"


class CategoriesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12))

        self.t = title("Categorías")
        self.s = subtitle("Elige una categoría para ver productos")

        root.add_widget(self.t)
        root.add_widget(self.s)

        # BOTÓN ATRÁS visible
        root.add_widget(back_button("⬅ Volver al inicio", self.go_home))

        self.scroll = ScrollView()
        self.grid = GridLayout(cols=1, spacing=dp(12), padding=[0, dp(10), 0, dp(10)], size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)

        root.add_widget(self.scroll)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        app = App.get_running_app()
        self.t.text = f"{app.restaurant_name} • Categorías"

        self.grid.clear_widgets()
        for cat in app.categories:
            self.grid.add_widget(category_button(cat, lambda _, c=cat: self.open_category(c)))

    def open_category(self, category):
        app = App.get_running_app()
        app.selected_category = category
        self.manager.current = "products"

    def go_home(self, *args):
        self.manager.current = "home"


class ProductsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12))

        self.t = title("Productos")
        self.s = subtitle("Nombre y precio")

        root.add_widget(self.t)
        root.add_widget(self.s)

        # BOTÓN ATRÁS visible
        root.add_widget(back_button("⬅ Volver a categorías", self.go_categories))

        self.scroll = ScrollView()
        self.grid = GridLayout(cols=1, spacing=dp(12), padding=[0, dp(10), 0, dp(10)], size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)

        root.add_widget(self.scroll)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        app = App.get_running_app()
        cat = app.selected_category

        self.t.text = f"{cat} • Productos"
        self.grid.clear_widgets()

        products = [p for p in app.products if p.get("categoria") == cat]

        if not products:
            self.grid.add_widget(Label(
                text="No hay productos en esta categoría.",
                color=MUTED,
                size_hint_y=None,
                height=dp(40)
            ))
            return

        for p in products:
            self.grid.add_widget(product_card(p.get("nombre", "Sin nombre"), p.get("precio", 0)))

    def go_categories(self, *args):
        self.manager.current = "categories"


# =========================
# APP PRINCIPAL
# =========================
class MenuApp(App):
    def build(self):
        data = load_json()

        self.restaurant_name = data.get("restaurant_name", "Restaurante")
        self.products = data.get("products", [])

        # categorías derivadas del JSON
        self.categories = sorted({p.get("categoria", "Otros") for p in self.products})
        self.selected_category = self.categories[0] if self.categories else ""

        sm = ScreenManager()
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(CategoriesScreen(name="categories"))
        sm.add_widget(ProductsScreen(name="products"))
        sm.current = "home"
        return sm


if __name__ == "__main__":
    MenuApp().run()
