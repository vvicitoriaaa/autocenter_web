"""
Модели автосалона. Таблицы уже существуют в PostgreSQL (база auto_center),
поэтому у всех моделей managed = False: Django их не создаёт и не меняет,
а только читает и пишет данные.

Правила предметной области, которых нет в БД (скидка <= 30 %, диапазоны),
проверяются здесь: ModelForm вызывает validators и clean() автоматически.
"""
from decimal import Decimal
from datetime import date

from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models

phone_validator = RegexValidator(
    r"^\+7\d{10}$", "Телефон в формате +7XXXXXXXXXX (после +7 ровно 10 цифр)."
)


# ---------- Справочники ----------

class Position(models.Model):
    positionid = models.AutoField(primary_key=True)
    name = models.CharField("Должность", max_length=100, unique=True)

    class Meta:
        managed = False
        db_table = "position"
        verbose_name = "Должность"
        verbose_name_plural = "Должности"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ClientCategory(models.Model):
    categoryid = models.AutoField(primary_key=True)
    subjecttype = models.CharField("Тип субъекта", max_length=50, unique=True)

    class Meta:
        managed = False
        db_table = "clientcategory"
        verbose_name = "Категория клиента"
        verbose_name_plural = "Категории клиентов"

    def __str__(self):
        return self.subjecttype


class PaymentMethod(models.Model):
    paymentmethodid = models.AutoField(primary_key=True)
    paymenttype = models.CharField("Способ оплаты", max_length=50, unique=True)

    class Meta:
        managed = False
        db_table = "paymentmethod"
        verbose_name = "Способ оплаты"
        verbose_name_plural = "Способы оплаты"

    def __str__(self):
        return self.paymenttype


class CarStatus(models.Model):
    statusid = models.AutoField(primary_key=True)
    state = models.CharField("Статус", max_length=50, unique=True)

    class Meta:
        managed = False
        db_table = "carstatus"
        verbose_name = "Статус автомобиля"
        verbose_name_plural = "Статусы автомобилей"

    def __str__(self):
        return self.state


# ---------- Основные таблицы ----------

class Supplier(models.Model):
    supplierid = models.AutoField(primary_key=True)
    name = models.CharField("Наименование", max_length=200)
    inn = models.CharField(
        "ИНН", max_length=12, unique=True,
        validators=[RegexValidator(r"^(\d{10}|\d{12})$", "ИНН: 10 или 12 цифр.")],
    )
    kpp = models.CharField(
        "КПП", max_length=9, null=True, blank=True,
        validators=[RegexValidator(r"^\d{9}$", "КПП: 9 цифр.")],
    )
    legaladdress = models.TextField("Юридический адрес")
    phone = models.CharField("Телефон", max_length=20, validators=[phone_validator])
    contactperson = models.CharField(
        "Контактное лицо", max_length=200, null=True, blank=True
    )

    class Meta:
        managed = False
        db_table = "supplier"
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Customer(models.Model):
    customerid = models.AutoField(primary_key=True)
    surname = models.CharField("Фамилия", max_length=100)
    name = models.CharField("Имя", max_length=100)
    patronymic = models.CharField("Отчество", max_length=100, null=True, blank=True)
    phone = models.CharField(
        "Телефон", max_length=20, unique=True, validators=[phone_validator]
    )
    email = models.EmailField("Email", max_length=100, null=True, blank=True)
    passportseries = models.CharField(
        "Серия паспорта", max_length=10,
        validators=[RegexValidator(r"^\d{4}$", "Серия паспорта: 4 цифры.")],
    )
    passportnumber = models.CharField(
        "Номер паспорта", max_length=10,
        validators=[RegexValidator(r"^\d{6}$", "Номер паспорта: 6 цифр.")],
    )
    registrationaddress = models.TextField("Адрес регистрации")
    category = models.ForeignKey(
        ClientCategory, on_delete=models.PROTECT, db_column="categoryid",
        verbose_name="Категория", related_name="customers",
    )

    class Meta:
        managed = False
        db_table = "customer"
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["surname", "name"]

    @property
    def full_name(self):
        return " ".join(p for p in (self.surname, self.name, self.patronymic) if p)

    def __str__(self):
        return self.full_name


class Seller(models.Model):
    sellerid = models.AutoField(primary_key=True)
    surname = models.CharField("Фамилия", max_length=100)
    name = models.CharField("Имя", max_length=100)
    patronymic = models.CharField("Отчество", max_length=100, null=True, blank=True)
    position = models.ForeignKey(
        Position, on_delete=models.PROTECT, db_column="positionid",
        verbose_name="Должность", related_name="sellers",
    )
    phone = models.CharField("Телефон", max_length=20, validators=[phone_validator])
    email = models.EmailField("Email", max_length=100, null=True, blank=True)
    birthdate = models.DateField("Дата рождения", null=True, blank=True)
    hiredate = models.DateField("Дата приёма на работу")
    commissionpercent = models.DecimalField(
        "Процент комиссии", max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        managed = False
        db_table = "seller"
        verbose_name = "Продавец"
        verbose_name_plural = "Продавцы"
        ordering = ["surname", "name"]

    @property
    def age(self):
        if self.birthdate:
            today = date.today()
            return today.year - self.birthdate.year - ((today.month, today.day) < (self.birthdate.month, self.birthdate.day))
        return None

    @property
    def full_name(self):
        return " ".join(p for p in (self.surname, self.name, self.patronymic) if p)

    def __str__(self):
        return self.full_name


class Car(models.Model):
    carid = models.AutoField(primary_key=True)
    vin = models.CharField(
        "VIN", max_length=17, unique=True,
        validators=[RegexValidator(
            r"^[A-Z0-9]{17}$",
            "VIN: ровно 17 символов, заглавные латинские буквы и цифры.",
        )],
    )
    brand = models.CharField("Марка", max_length=100)
    model = models.CharField("Модель", max_length=100)
    year = models.IntegerField(
        "Год выпуска", null=True, blank=True,
        validators=[MinValueValidator(1990), MaxValueValidator(2026)],
    )
    color = models.CharField("Цвет", max_length=50)
    price = models.DecimalField(
        "Цена, ₽", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    status = models.ForeignKey(
        CarStatus, on_delete=models.PROTECT, db_column="statusid",
        verbose_name="Статус", related_name="cars",
    )
    supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT, db_column="supplierid",
        verbose_name="Поставщик", related_name="cars",
    )

    class Meta:
        managed = False
        db_table = "car"
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ["brand", "model"]

    def __str__(self):
        return f"{self.brand} {self.model} ({self.vin})"


class Sale(models.Model):
    saleid = models.AutoField(primary_key=True)
    contractnumber = models.CharField("Номер договора", max_length=50, unique=True)
    saledate = models.DateField(
        "Дата сделки",
        validators=[MaxValueValidator(date(2026, 12, 31))]
    )
    amount = models.DecimalField(
        "Сумма, ₽", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    paymentmethod = models.ForeignKey(
        PaymentMethod, on_delete=models.PROTECT, db_column="paymentmethodid",
        verbose_name="Способ оплаты", related_name="sales",
    )
    discount = models.DecimalField(
        "Скидка, ₽", max_digits=10, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0)],
    )
    car = models.OneToOneField(
        Car, on_delete=models.PROTECT, db_column="carid", null=True,
        verbose_name="Автомобиль", related_name="sale",
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, db_column="customerid",
        verbose_name="Клиент", related_name="sales",
    )
    seller = models.ForeignKey(
        Seller, on_delete=models.PROTECT, db_column="sellerid",
        verbose_name="Продавец", related_name="sales",
    )

    class Meta:
        managed = False
        db_table = "sale"
        verbose_name = "Сделка"
        verbose_name_plural = "Сделки"
        ordering = ["-saledate", "-saleid"]

    def clean(self):
        if self.amount is not None and self.discount is not None:
            if self.discount > self.amount * Decimal("0.30"):
                raise ValidationError(
                    {"discount": "Скидка не может превышать 30% от суммы сделки."}
                )

    @property
    def final_amount(self):
        return self.amount - (self.discount or 0)

    def __str__(self):
        return f"Договор {self.contractnumber}"


class AuditLog(models.Model):
    """Журнал изменений, его ведут триггеры БД. Только для чтения."""
    logid = models.AutoField(primary_key=True)
    table_name = models.CharField("Таблица", max_length=50)
    operation = models.CharField("Операция", max_length=10)
    record_id = models.IntegerField("ID записи", null=True, blank=True)
    old_values = models.TextField("Старые значения", null=True, blank=True)
    new_values = models.TextField("Новые значения", null=True, blank=True)
    changed_at = models.DateTimeField("Время изменения", null=True, blank=True)
    changed_by = models.CharField("Кто изменил", max_length=100, null=True, blank=True)

    class Meta:
        managed = False
        db_table = "audit_log"
        verbose_name = "Запись журнала"
        verbose_name_plural = "Журнал изменений"
        ordering = ["-logid"]