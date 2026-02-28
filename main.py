from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ListProperty
from kivy.clock import Clock
from kivy.storage.jsonstore import JsonStore
import json
import os
from datetime import datetime
import uuid
import random
import math
import requests
import webbrowser
import urllib.parse

# Автоматическая адаптация под размер экрана
from kivy.core.window import Window
from kivy.metrics import dp

# Устанавливаем размер для мобильных устройств
if Window.width < 400:
    Window.size = (360, 640)
else:
    Window.size = (400, 700)

class Driver:
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', str(uuid.uuid4()))
        self.name = kwargs.get('name', '')
        self.phone = kwargs.get('phone', '')
        self.car_brand = kwargs.get('car_brand', '')
        self.car_model = kwargs.get('car_model', '')
        self.car_color = kwargs.get('car_color', '')
        self.license_plate = kwargs.get('license_plate', '')
        self.email = kwargs.get('email', '')
        self.rating = kwargs.get('rating', 5.0)
        self.balance = kwargs.get('balance', 500.0)
        self.is_online = kwargs.get('is_online', False)
        self.total_rides = kwargs.get('total_rides', 0)
        self.city = kwargs.get('city', 'Москва')
        self.password = kwargs.get('password', '')
        self.blocked = kwargs.get('blocked', False)
        self.auto_login = kwargs.get('auto_login', False)

class Passenger:
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', str(uuid.uuid4()))
        self.name = kwargs.get('name', '')
        self.phone = kwargs.get('phone', '')
        self.email = kwargs.get('email', '')
        self.rating = kwargs.get('rating', 5.0)
        self.balance = kwargs.get('balance', 0.0)
        self.password = kwargs.get('password', '')
        self.auto_login = kwargs.get('auto_login', False)
        self.favorite_addresses = kwargs.get('favorite_addresses', [])

class TaxiController:
    def __init__(self):
        self.drivers = {}
        self.passengers = {}
        self.rides = {}
        self.current_user = None
        self.user_type = None
        self.store = JsonStore('taxi_data.json')
        self.load_data()
    
    def save_data(self):
        data = {
            'drivers': {k: self._driver_to_dict(v) for k, v in self.drivers.items()},
            'passengers': {k: self._passenger_to_dict(v) for k, v in self.passengers.items()},
            'current_user': self.current_user.id if self.current_user else None,
            'user_type': self.user_type
        }
        self.store.put('data', **data)
    
    def load_data(self):
        try:
            if 'data' in self.store:
                data = self.store.get('data')
                # Загрузка водителей
                drivers_data = data.get('drivers', {})
                for driver_id, driver_data in drivers_data.items():
                    self.drivers[driver_id] = Driver(**driver_data)
                
                # Загрузка пассажиров
                passengers_data = data.get('passengers', {})
                for passenger_id, passenger_data in passengers_data.items():
                    self.passengers[passenger_id] = Passenger(**passenger_data)
                
                # Автовход
                user_id = data.get('current_user')
                user_type = data.get('user_type')
                if user_id and user_type == 'driver' and user_id in self.drivers:
                    self.current_user = self.drivers[user_id]
                    self.user_type = 'driver'
                elif user_id and user_type == 'passenger' and user_id in self.passengers:
                    self.current_user = self.passengers[user_id]
                    self.user_type = 'passenger'
        except:
            pass
    
    def _driver_to_dict(self, driver):
        return {attr: getattr(driver, attr) for attr in [
            'id', 'name', 'phone', 'email', 'car_brand', 'car_model',
            'car_color', 'license_plate', 'rating', 'balance', 'is_online',
            'total_rides', 'city', 'password', 'blocked', 'auto_login'
        ]}
    
    def _passenger_to_dict(self, passenger):
        return {attr: getattr(passenger, attr) for attr in [
            'id', 'name', 'phone', 'email', 'rating', 'balance',
            'password', 'auto_login', 'favorite_addresses'
        ]}

class MainScreen(Screen):
    pass

class DriverAuthScreen(Screen):
    def login(self, phone, password):
        controller = App.get_running_app().controller
        for driver in controller.drivers.values():
            if driver.phone == phone and driver.password == password:
                controller.current_user = driver
                controller.user_type = 'driver'
                driver.auto_login = True
                controller.save_data()
                return True
        return False
    
    def register(self, data):
        controller = App.get_running_app().controller
        
        # Проверка уникальности
        for driver in controller.drivers.values():
            if driver.phone == data['phone']:
                return False, "Телефон уже зарегистрирован"
        
        driver = Driver(**data)
        controller.drivers[driver.id] = driver
        controller.save_data()
        return True, "Регистрация успешна"

class PassengerAuthScreen(Screen):
    def login(self, phone, password):
        controller = App.get_running_app().controller
        for passenger in controller.passengers.values():
            if passenger.phone == phone and passenger.password == password:
                controller.current_user = passenger
                controller.user_type = 'passenger'
                passenger.auto_login = True
                controller.save_data()
                return True
        return False
    
    def register(self, data):
        controller = App.get_running_app().controller
        
        for passenger in controller.passengers.values():
            if passenger.phone == data['phone']:
                return False, "Телефон уже зарегистрирован"
        
        passenger = Passenger(**data)
        controller.passengers[passenger.id] = passenger
        controller.save_data()
        return True, "Регистрация успешна"

class DriverMainScreen(Screen):
    def update_balance_label(self):
        if hasattr(self, 'balance_label'):
            balance = App.get_running_app().controller.current_user.balance
            self.balance_label.text = f"Баланс: {balance} руб."
    
    def on_enter(self):
        self.update_balance_label()

class PassengerMainScreen(Screen):
    pass

class TaxiApp(App):
    controller = TaxiController()
    
    def build(self):
        from kivy.lang import Builder
        # Загружаем KV файл
        if os.path.exists('app.kv'):
            Builder.load_file('app.kv')
        
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(DriverAuthScreen(name='driver_auth'))
        sm.add_widget(PassengerAuthScreen(name='passenger_auth'))
        sm.add_widget(DriverMainScreen(name='driver_main'))
        sm.add_widget(PassengerMainScreen(name='passenger_main'))
        
        # Автоматический переход если пользователь уже вошел
        if self.controller.current_user:
            if self.controller.user_type == 'driver':
                sm.current = 'driver_main'
            else:
                sm.current = 'passenger_main'
        
        return sm

if __name__ == '__main__':
    TaxiApp().run()