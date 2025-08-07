from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.app import MDApp
from kivy.properties import StringProperty
from kivy.clock import Clock
from kivymd.uix.list import OneLineAvatarIconListItem, IconLeftWidget, OneLineIconListItem
from kivymd.toast.kivytoast.kivytoast import toast

import json
import os

from brdocvalidator import check_email
from utlil import senha_forte
from database import validate_user, add_user,check_mail, update_password, search_by_field

from classes.agro_loja import AgroLojacreen

Window.size = (350, 580)

global screen

Builder.load_file('views/splashscreen.kv')
Builder.load_file('views/auth/loginscreen.kv')
Builder.load_file('views/auth/clicabletextfield.kv')
Builder.load_file('views/auth/registerscreen.kv')
Builder.load_file('views/auth/forgetscreen.kv')
Builder.load_file('views/menuscreen.kv')

# Telas de cadastro
# Builder.load_file('views/termos/agroruralscreen.kv')
Builder.load_file('views/termos/agrolojascreen.kv')
# Builder.load_file('views/termos/semlojascreen.kv')

screen = ScreenManager()

class SplashScreen(Screen):
    pass

class LoginScreen(Screen):
    # Valida o campo de email
    def set_error_username_message(self, instance):
        retorno = check_email(instance.text)
        if retorno:
            instance.error = False
        else:
            instance.error = True

    def set_error_password_message(self, instance):
        if senha_forte(instance.text):
            instance.error = False
        else:
            instance.error = True  

    def logar(self, email, password):
        
        email_valid = check_email(email)
        password_valid = senha_forte(password)
        if email_valid and password_valid:  
            retorno = validate_user(email, password)
            if isinstance(retorno, str):
                retorno = json.loads(retorno)
            if retorno["status"] == 'success' and retorno["valid"]:
                with open('autenticado.txt', 'w') as a:
                    a.write(str(email))
                screen.current = 'menu'
            else:
                
                toast(f"{retorno['message']}", [0,0,0,1])
        else:
            
            toast("Preencha todos os campos", [0,0,0,1])

class RegisterScreen(Screen):  
    def registrar(self, email, password, nome):
        
        name_valid = True if len(nome) >= 3 else False       
        email_valid = check_email(email)
        password_valid = senha_forte(password)
        
        if email_valid and password_valid and name_valid:
            retorno = add_user(username=email, password=password, name=nome)
            if isinstance(retorno, str):
                retorno = json.loads(retorno)
            if retorno["status"] == 'success' and retorno["valid"]:
                self.ids.name.text = ''
                self.ids.username.text = ''
                self.ids.password.ids.text_field.text = ''
                # self.ids.error_message.opacity= 1.0
                # self.ids.error_message.text_color = 'green'
                # self.ids.error_message.text = retorno["message"]
                # Clock.schedule_once(lambda dt: self.hide_error_message(), 2) # 2 segundos
                toast(f"Registro salvo com sucesso.", [0,0,0,1])
            else:
                toast(f"{retorno['message']}", [0,0,0,1])
        else:
            # self.ids.error_message.opacity= 1.0
            toast("Preencha todos os campos", [0,0,0,1])

    # def hide_error_message(self):
    #     self.ids.error_message.opacity= 0.0

    # Valida os campos
    def set_error_name_message(self, instance):        
        if len(instance.text) >= 3:
            instance.error = False
        else:
            instance.error = True

    def set_error_username_message(self, instance):
        retorno = check_email(instance.text)
        if retorno:
            instance.error = False
        else:
            instance.error = True

    def set_error_password_message(self, instance): 
        if senha_forte(instance.text):
            instance.error = False
        else:
            instance.error = True  
   
    # TopBar return
    def return_to_login(self):
        screen.current = 'login'

class ClickableTextField(Screen):
    text = StringProperty()
    hint_text = StringProperty()
    helper_text = StringProperty()

class ForgetScreen(Screen):
    # TopBar return
    def return_to_login(self):
        screen.current = 'login'
    
    def set_error_username_message(self, instance):
        retorno = check_email(instance.text)
        if retorno:
            instance.error = False
        else:
            instance.error = True

    def set_error_password_message(self, instance):
        if senha_forte(instance.text):
            instance.error = False
        else:
            instance.error = True 

    def redefinir(self, username, password):
       
        if check_mail(username):
            retorno = update_password(username=username, pwd=password)
            if retorno:                
                self.ids.username.text = ''
                self.ids.password.ids.text_field.text = ''           
                toast("Registro salvo com sucesso.", [0,0,0,1])
            else:
                toast('Não foi possível atulizar sua senha', [0,0,0,1])
        else:
            toast('Este email não está cadastrado.', [0,0,0,1])

class MenuScreen(Screen):
    
    def on_enter(self, *args):
        nome = list(open('autenticado.txt', 'r'))       
        retorno = search_by_field(field="username", value=nome[0]) # busca dados do usuário no bd
         
        if isinstance(retorno, str):
            retorno = json.loads(retorno)
        if retorno["status"] == True:
            # self.ids.usuario_logado.text = retorno["data"]["name"]
            self.ids.name_id.text = retorno["data"]["name"]
        
        self.menu = {
            "TF Agrotóxico Rural": ["abrir_agro_rural","tractor"],
            "TF Agrotóxico Loja": ["abrir_agro_loja","store"],
            "TF Sementes Loja": ["abrir_sem_loja","seed"],
        }

        self.carrega_lista()

    def carrega_lista(self):
        self.ids.menu_list.clear_widgets()
        for menu_item, command in self.menu.items():
            self.cria_item_lista(menu_item, command)
        

    def search_item(self, instance):
        self.ids.menu_list.clear_widgets()

        termo_pesquisa = instance.text
        resultado = {k: v for k, v in self.menu.items() if termo_pesquisa in k.lower()}
        
        if resultado:
            for menu_item, command in resultado.items():
                self.cria_item_lista(menu_item, command)
        else:
            toast("Não foram encontradas correspondências.", [0, 0, 0, 1])
    
    def cria_item_lista(self, menu_item, command):
        
        icon_widget = IconLeftWidget(icon=command[1])
        icon_widget.theme_text_color = "Custom"
        icon_widget.text_color = (1, 1, 1, 1)
        item = OneLineIconListItem(                
            icon_widget,
            text= menu_item,                
            on_release = lambda x, cmd =command[0]: self.executa_command(cmd),
        )
        item.theme_text_color= "Custom"
        item.bg_color = 'blue'
        item.text_color = (1, 1, 1, 1)
        icon_widget.text
            
        self.ids.menu_list.add_widget(item)

    def executa_command(self, command):
        if command == "abrir_agro_rural":
            self.abrir_agro_rural()
        elif command == "abrir_agro_loja":
            self.abrir_agro_loja()
        elif command == "abrir_sem_loja()":
            self.abrir_sem_loja()
    
    def abrir_agro_rural(self):
        screen.current = "agrorural"
    
    def abrir_agro_loja(self):
        screen.current = "agroloja"

    def abrir_sem_loja(self):
        screen.current = "semloja"

class MainApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'TF Agro'

    def build(self):   
        
        screen.add_widget(SplashScreen(name='splash'))
        screen.add_widget(LoginScreen(name='login'))
        screen.add_widget(ClickableTextField(name='clicabletext'))
        screen.add_widget(RegisterScreen(name='register'))
        screen.add_widget(ForgetScreen(name='forgetpass'))
        screen.add_widget(MenuScreen(name='menu'))

        screen.add_widget(AgroLojacreen(name="agroloja"))

        return screen
    
    def on_stop(self):
        if os.path.exists('autenticado.txt'):
            os.remove('autenticado.txt')
        return super().on_stop()
    
    def on_start(self):
        # Bind the username and password fields to their respective validation methods
        login_screen = self.root.get_screen('login')
        login_screen.ids.username.bind(           
            on_text_validate=login_screen.set_error_username_message,
            on_focus=login_screen.set_error_username_message,
        )
        login_screen.ids.password.bind(           
            on_text_validate=login_screen.set_error_password_message,
            on_focus=login_screen.set_error_password_message,
        )
        
        register_screen = self.root.get_screen('register')
        register_screen.ids.name.bind(
            on_text_validate=register_screen.set_error_name_message,
            on_focus=register_screen.set_error_name_message,
        )
        register_screen.ids.username.bind(
            on_text_validate=register_screen.set_error_username_message,
            on_focus=register_screen.set_error_username_message,
        )
       
        register_screen.ids.password.ids.text_field.bind(
            on_text_validate=register_screen.set_error_password_message,
            on_focus=register_screen.set_error_password_message,
        )

        forget_screen = self.root.get_screen('forgetpass')
        forget_screen.ids.username.bind(
            on_text_validate=forget_screen.set_error_username_message,
            on_focus=forget_screen.set_error_username_message,
        )

        forget_screen.ids.password.ids.text_field.bind(
            on_text_validate=forget_screen.set_error_password_message,
            on_focus=forget_screen.set_error_password_message,
        )

    
MainApp().run()