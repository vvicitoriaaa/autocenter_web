from django import forms
from decimal import Decimal
from datetime import date
from .models import Car, Sale, Customer, Seller, Supplier

# Общий CSS-класс Bootstrap для всех полей
FC = {'class': 'form-control'}
class CarForm(forms.ModelForm):
    """Форма добавления/редактирования автомобиля."""
    class Meta:
        model = Car
        fields = ['vin', 'brand', 'model', 'year', 'color', 'price', 'status', 'supplier']
        widgets = {
            'vin': forms.TextInput(attrs={**FC, 'pattern': '[A-Z0-9]{17}', 'maxlength': 17,
                'title': 'VIN: ровно 17 символов, заглавные латинские буквы и цифры',
                'placeholder': 'Например: XTA210930D2738491'}),
            'brand': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]+',
                'title': 'Марка: только буквы', 'placeholder': 'Например: BMW'}),
            'model': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё0-9\s\-]+',
                'title': 'Модель: буквы и цифры', 'placeholder': 'Например: X5'}),
            'year': forms.NumberInput(attrs={**FC, 'min': 1990, 'max': 2026,
                'title': 'Год выпуска: от 1990 до 2026', 'placeholder': 'Например: 2024'}),
            'color': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]+',
                'title': 'Цвет: только буквы', 'placeholder': 'Например: Белый'}),
            'price': forms.NumberInput(attrs={**FC, 'min': 0.01, 'step': 0.01,
                'title': 'Цена: только число', 'placeholder': 'Например: 1500000.00'}),
            'status': forms.Select(attrs=FC),
            'supplier': forms.Select(attrs=FC),
        }
    def clean_year(self):
        """Проверка: год выпуска от 1990 до 2026."""
        year = self.cleaned_data.get('year')
        if year and (year < 1990 or year > 2026):
            raise forms.ValidationError("Год выпуска должен быть от 1990 до 2026.")
        return year

class SaleForm(forms.ModelForm):
    """Форма оформления сделки."""
    saledate = forms.DateField(
        label='Дата сделки', input_formats=['%d.%m.%Y'],
        error_messages={'invalid': 'Дата должна быть в формате ДД.ММ.ГГГГ'}
    )
    class Meta:
        model = Sale
        fields = ['contractnumber', 'saledate', 'amount', 'paymentmethod',
                  'discount', 'car', 'customer', 'seller']
        widgets = {
            'contractnumber': forms.TextInput(attrs={**FC, 'placeholder': 'Например: ДК-2026-0301'}),
            'saledate': forms.TextInput(attrs={**FC, 'class': 'form-control date-mask',
                'placeholder': 'ДД.ММ.ГГГГ', 'maxlength': '10', 'pattern': r'\d{2}\.\d{2}\.\d{4}',
                'title': 'Дата в формате ДД.ММ.ГГГГ', 'autocomplete': 'off'}),
            'amount': forms.NumberInput(attrs={**FC, 'step': '0.01', 'min': '0.01'}),
            'paymentmethod': forms.Select(attrs=FC),
            'discount': forms.NumberInput(attrs={**FC, 'step': '0.01', 'min': '0'}),
            'car': forms.Select(attrs=FC),
            'customer': forms.Select(attrs=FC),
            'seller': forms.Select(attrs=FC),
        }
    def clean_discount(self):
        """Проверка: скидка не больше 30% от суммы сделки."""
        discount = self.cleaned_data.get('discount')
        amount = self.cleaned_data.get('amount')
        if discount and amount and discount > amount * Decimal("0.30"):
            raise forms.ValidationError("Скидка не может превышать 30% от суммы сделки.")
        return discount
    def clean_saledate(self):
        """Проверка: год сделки не больше 2026."""
        saledate = self.cleaned_data.get('saledate')
        if saledate and saledate.year > 2026:
            raise forms.ValidationError("Год сделки не может быть больше 2026.")
        return saledate

class CustomerForm(forms.ModelForm):
    """Форма регистрации клиента."""
    birthdate = forms.DateField(
        label='Дата рождения', input_formats=['%d.%m.%Y'],
        required=False, error_messages={'invalid': 'Дата в формате ДД.ММ.ГГГГ'}
    )
    class Meta:
        model = Customer
        fields = ['surname', 'name', 'patronymic', 'phone', 'email',
                  'passportseries', 'passportnumber', 'registrationaddress', 'category', 'birthdate']
        widgets = {
            'surname': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]+',
                'title': 'Фамилия: только буквы', 'placeholder': 'Например: Иванов'}),
            'name': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]+',
                'title': 'Имя: только буквы'}),
            'patronymic': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]*',
                'title': 'Отчество: только буквы'}),
            'phone': forms.TextInput(attrs={**FC, 'pattern': '\+7\d{10}', 'maxlength': 12,
                'title': 'Телефон: +7 и 10 цифр', 'placeholder': '+7XXXXXXXXXX'}),
            'email': forms.EmailInput(attrs={**FC, 'placeholder': 'example@mail.ru'}),
            'passportseries': forms.TextInput(attrs={**FC, 'pattern': '\d{4}', 'maxlength': 4,
                'title': 'Серия паспорта: 4 цифры', 'placeholder': '1234'}),
            'passportnumber': forms.TextInput(attrs={**FC, 'pattern': '\d{6}', 'maxlength': 6,
                'title': 'Номер паспорта: 6 цифр', 'placeholder': '123456'}),
            'registrationaddress': forms.Textarea(attrs={**FC, 'rows': 3,
                'placeholder': 'г. Тюмень, ул. Ленина, д. 5'}),
            'category': forms.Select(attrs=FC),
            'birthdate': forms.TextInput(attrs={**FC, 'class': 'form-control date-mask',
                'placeholder': 'ДД.ММ.ГГГГ', 'maxlength': '10', 'autocomplete': 'off'}),
        }
    def clean_birthdate(self):
        """Проверка: клиент должен быть не младше 18 лет."""
        birthdate = self.cleaned_data.get('birthdate')
        if birthdate:
            today = date.today()
            age = today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
            if age < 18:
                raise forms.ValidationError("Клиент должен быть не младше 18 лет.")
        return birthdate

class SellerForm(forms.ModelForm):
    """Форма добавления/редактирования продавца."""
    hiredate = forms.DateField(
        label='Дата приёма на работу', input_formats=['%d.%m.%Y'],
        error_messages={'invalid': 'Дата в формате ДД.ММ.ГГГГ'}
    )
    class Meta:
        model = Seller
        fields = ['surname', 'name', 'patronymic', 'position', 'phone',
                  'email', 'birthdate', 'hiredate', 'commissionpercent']
        widgets = {
            'surname': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]+', 'title': 'Фамилия: только буквы'}),
            'name': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]+', 'title': 'Имя: только буквы'}),
            'patronymic': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\-]*', 'title': 'Отчество: только буквы'}),
            'position': forms.Select(attrs=FC),
            'phone': forms.TextInput(attrs={**FC, 'pattern': '\+7\d{10}', 'maxlength': 12,
                'title': 'Телефон: +7 и 10 цифр', 'placeholder': '+7XXXXXXXXXX'}),
            'email': forms.EmailInput(attrs={**FC, 'placeholder': 'seller@auto.ru'}),
            'birthdate': forms.TextInput(attrs={**FC, 'class': 'form-control date-mask',
                'placeholder': 'ДД.ММ.ГГГГ', 'maxlength': '10', 'autocomplete': 'off'}),
            'hiredate': forms.TextInput(attrs={**FC, 'class': 'form-control date-mask',
                'placeholder': 'ДД.ММ.ГГГГ', 'maxlength': '10', 'pattern': r'\d{2}\.\d{2}\.\d{4}',
                'title': 'Дата в формате ДД.ММ.ГГГГ', 'autocomplete': 'off'}),
            'commissionpercent': forms.NumberInput(attrs={**FC, 'min': 0, 'max': 100, 'step': 0.01,
                'title': 'Процент комиссии: от 0 до 100'}),
        }
    def clean_hiredate(self):
        """Проверка: год приёма не больше 2026."""
        hiredate = self.cleaned_data.get('hiredate')
        if hiredate and hiredate.year > 2026:
            raise forms.ValidationError("Год приёма на работу не может быть больше 2026.")
        return hiredate

class SupplierForm(forms.ModelForm):
    """Форма добавления/редактирования поставщика."""
    class Meta:
        model = Supplier
        fields = ['name', 'inn', 'kpp', 'legaladdress', 'phone', 'contactperson']
        widgets = {
            'name': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё0-9\s\.\-]+',
                'title': 'Наименование: буквы, цифры, точки, дефисы', 'placeholder': 'ООО АвтоИмпорт'}),
            'inn': forms.TextInput(attrs={**FC, 'pattern': '\d{10}|\d{12}', 'maxlength': 12,
                'title': 'ИНН: 10 или 12 цифр', 'placeholder': '7712345678'}),
            'kpp': forms.TextInput(attrs={**FC, 'pattern': '\d{9}', 'maxlength': 9,
                'title': 'КПП: 9 цифр', 'placeholder': '771201001'}),
            'legaladdress': forms.Textarea(attrs={**FC, 'rows': 3,
                'placeholder': 'г. Москва, ул. Автомобильная, 1'}),
            'phone': forms.TextInput(attrs={**FC, 'pattern': '\+7\d{10}', 'maxlength': 12,
                'title': 'Телефон: +7 и 10 цифр', 'placeholder': '+7XXXXXXXXXX'}),
            'contactperson': forms.TextInput(attrs={**FC, 'pattern': '[A-Za-zА-Яа-яЁё\s\.]+',
                'title': 'ФИО: только буквы', 'placeholder': 'Иванов И.И.'}),
        }