"""ITACHI for Android (Kivy). Shares core.py and ai.py with the desktop app."""
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

import ai
import core

KV = """
BoxLayout:
    orientation: 'vertical'
    TabbedPanel:
        do_default_tab: False
        TabbedPanelItem:
            text: 'Tasks'
            on_release: app.refresh()
            BoxLayout:
                orientation: 'vertical'
                padding: 6
                spacing: 6
                TextInput:
                    id: title
                    hint_text: 'Task'
                    multiline: False
                    size_hint_y: None
                    height: '44dp'
                BoxLayout:
                    size_hint_y: None
                    height: '44dp'
                    spacing: 6
                    TextInput:
                        id: due
                        hint_text: 'Due YYYY-MM-DD'
                        multiline: False
                    Spinner:
                        id: priority
                        text: 'Normal'
                        values: ['High', 'Normal', 'Low']
                        size_hint_x: 0.5
                    Button:
                        text: 'Add'
                        size_hint_x: 0.4
                        on_release: app.add(title.text, due.text, priority.text)
                Label:
                    id: error
                    color: 1, 0.3, 0.3, 1
                    size_hint_y: None
                    height: '24dp'
                ScrollView:
                    GridLayout:
                        id: tasks
                        cols: 1
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
        TabbedPanelItem:
            text: 'Briefing'
            on_release: briefing.text = app.briefing()
            ScrollView:
                Label:
                    id: briefing
                    text_size: self.width - 20, None
                    size_hint_y: None
                    height: self.texture_size[1] + 20
        TabbedPanelItem:
            text: 'Chat'
            BoxLayout:
                orientation: 'vertical'
                padding: 6
                spacing: 6
                TextInput:
                    id: key
                    hint_text: 'Gemini API key (kept on this phone)'
                    password: True
                    multiline: False
                    size_hint_y: None
                    height: '44dp'
                    on_text: app.store.set('api_key', self.text.strip())
                ScrollView:
                    Label:
                        id: log
                        text_size: self.width - 20, None
                        size_hint_y: None
                        height: self.texture_size[1] + 20
                BoxLayout:
                    size_hint_y: None
                    height: '44dp'
                    spacing: 6
                    TextInput:
                        id: message
                        hint_text: 'Message'
                        multiline: False
                    Button:
                        id: send
                        text: 'Send'
                        size_hint_x: 0.3
                        on_release: app.send(message.text)
"""


class ItachiApp(App):
    title = "ITACHI"

    def build(self):
        self.store = core.Store(f"{self.user_data_dir}/itachi.db")
        self.history = []
        self.root_widget = Builder.load_string(KV)
        self.root_widget.ids.key.text = self.store.get("api_key")
        self.refresh()
        return self.root_widget

    def refresh(self):
        box = self.root_widget.ids.tasks
        box.clear_widgets()
        for task_id, title, due, priority in self.store.open_tasks():
            row = BoxLayout(size_hint_y=None, height="44dp", spacing=4)
            row.add_widget(Label(text=f"{title}\n{due or ''} {priority}", halign="left", font_size="13sp"))
            for text, action in (("Done", self.store.complete), ("Del", self.store.delete)):
                button = Button(text=text, size_hint_x=0.25)
                button.bind(on_release=lambda _b, a=action, i=task_id: (a(i), self.refresh()))
                row.add_widget(button)
            box.add_widget(row)

    def add(self, title, due, priority):
        ids = self.root_widget.ids
        try:
            self.store.add(title, due, priority)
        except ValueError as err:
            ids.error.text = str(err)
            return
        ids.error.text = ""
        ids.title.text = ids.due.text = ""
        self.refresh()

    def briefing(self):
        return core.briefing(self.store.open_tasks())

    def write(self, line):
        self.root_widget.ids.log.text += line + "\n\n"

    def send(self, text):
        ids = self.root_widget.ids
        text, key = text.strip(), ids.key.text.strip()
        if not text or ids.send.disabled:
            return
        if not key:
            self.write("Paste your Gemini API key above first.")
            return
        ids.message.text = ""
        ids.send.disabled = True
        self.write("You: " + text)
        request = self.history[-10:] + [("user", text)]

        def work():
            try:
                reply, ok = ai.ask(key, request, self.store.get("model") or ai.DEFAULT_MODEL), True
            except Exception as err:
                reply, ok = str(err), False
            Clock.schedule_once(lambda _dt: done(reply, ok))

        def done(reply, ok):
            self.write(("ITACHI: " if ok else "Error: ") + reply)
            if ok:
                self.history.extend([("user", text), ("model", reply)])
            ids.send.disabled = False

        threading.Thread(target=work, daemon=True).start()


if __name__ == "__main__":
    ItachiApp().run()
