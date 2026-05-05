from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle

# উইন্ডোর সাইজ মোবাইলের জন্য সেট করুন
Window.size = (360, 640)

class LoginScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 15
        
        # লোগো
        logo = Image(source='mobile_assets/three.png', size_hint=(1, 0.2))
        self.add_widget(logo)
        
        # ওয়েলকাম টেক্সট
        welcome_label = Label(
            text='Welcome Back!', 
            font_size='24sp',
            size_hint=(1, 0.1),
            color=(0.2, 0.6, 1, 1)
        )
        self.add_widget(welcome_label)
        
        # ইউজারনেম ফিল্ড
        self.username = TextInput(
            hint_text='Username',
            size_hint=(1, 0.08),
            multiline=False
        )
        self.add_widget(self.username)
        
        # পাসওয়ার্ড ফিল্ড
        self.password = TextInput(
            hint_text='Password',
            size_hint=(1, 0.08),
            password=True,
            multiline=False
        )
        self.add_widget(self.password)
        
        # লগইন বাটন
        login_btn = Button(
            text='LOGIN',
            size_hint=(1, 0.08),
            background_color=(0.2, 0.6, 1, 1)
        )
        login_btn.bind(on_press=self.login_callback)
        self.add_widget(login_btn)
        
        # স্ট্যাটাস লেবেল
        self.status = Label(
            text='',
            size_hint=(1, 0.05),
            color=(1, 0, 0, 1)
        )
        self.add_widget(self.status)
    
    def login_callback(self, instance):
        username = self.username.text
        password = self.password.text
        
        if not username or not password:
            self.status.text = 'Please enter username and password'
            return
        
        # ডেভেলপার কন্টাক্ট দেখান
        self.status.text = 'Contact: siddikjewell2@gmail.com'
        self.status.color = (0, 1, 0, 1)

class MeritApp(App):
    def build(self):
        return LoginScreen()

if __name__ == '__main__':
    MeritApp().run()