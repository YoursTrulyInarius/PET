from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen, ScreenManager
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.picker import MDDatePicker
from kivy.properties import StringProperty
from expense_db import add_expense, fetch_month, delete_expense
from datetime import datetime

CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Other"]

class HomeScreen(Screen):
    pass
class AddScreen(Screen):
    pass

sm = ScreenManager()
sm.add_widget(HomeScreen())
sm.add_widget(AddScreen())

class ExpenseApp(MDApp):
    def build(self):
        self.title = "Personal Expense Tracker"
        return Builder.load_file("tracker.kv")

    def on_start(self):
        self.refresh_home()

    def today(self):
        return datetime.today().strftime("%m/%d/%Y")

    def refresh_home(self):
        year_month = datetime.today().strftime("%Y-%m")
        rows = fetch_month(year_month)
        total = sum(r['amount'] for r in rows)
        home = self.root.get_screen('home')
        home.ids.total.text = f"${total:.2f}"
        home.ids.rv.data = [
            {'expense_id': r['id'],
             'lbl': f"${r['amount']:.2f} – {r['category']}",
             'sub': f"{r['date']}  {r['desc']}"}
            for r in rows
        ]

    def open_category_menu(self, field):
        menu_items = [{"text": c, "viewclass": "OneLineListItem",
                       "on_release": lambda x=c: self.set_category(field, x)} for c in CATEGORIES]
        MDDropdownMenu(caller=field, items=menu_items, width_mult=4).open()

    def set_category(self, field, text):
        field.text = text
        MDDropdownMenu.dismiss()

    def open_date_picker(self, field):
        picker = MDDatePicker()
        picker.bind(on_save=lambda _, d, __: setattr(field, 'text', d.strftime("%m/%d/%Y")))
        picker.open()

    def save_expense(self):
        scr = self.root.get_screen('add')
        try:
            amount = float(scr.ids.amount.text)
            category = scr.ids.category.text
            desc = scr.ids.desc.text
            date = datetime.strptime(scr.ids.date.text, "%m/%d/%Y").strftime("%Y-%m-%d")
            add_expense(amount, category, desc, date)
            self.refresh_home()
            scr.ids.amount.text = ''
            scr.ids.category.text = ''
            scr.ids.desc.text = ''
            self.root.current = 'home'
        except Exception as e:
            from kivymd.uix.snackbar import Snackbar
            Snackbar(text=f"Error: {e}").open()

    def delete_expense(self, eid):
        delete_expense(eid)
        self.refresh_home()

if __name__ == '__main__':
    ExpenseApp().run()