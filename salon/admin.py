from django.contrib import admin
from .models import (
    Position, ClientCategory, PaymentMethod, CarStatus,
    Supplier, Customer, Seller, Car, Sale, AuditLog,
)

# Справочники
@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    """Админка справочника должностей."""
    list_display = ("name",)
    search_fields = ("name",)

@admin.register(ClientCategory)
class ClientCategoryAdmin(admin.ModelAdmin):
    """Админка справочника категорий клиентов."""
    list_display = ("subjecttype",)

@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    """Админка справочника способов оплаты."""
    list_display = ("paymenttype",)

@admin.register(CarStatus)
class CarStatusAdmin(admin.ModelAdmin):
    """Админка справочника статусов автомобилей."""
    list_display = ("state",)

# основные таблицы
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    """Админка поставщиков: поиск по названию и ИНН."""
    list_display = ("name", "inn", "kpp", "phone", "contactperson")
    search_fields = ("name", "inn")
    list_filter = ("name",)

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Админка клиентов: поиск по ФИО и телефону, фильтр по категории."""
    list_display = ("surname", "name", "patronymic", "phone", "category")
    search_fields = ("surname", "name", "phone")
    list_filter = ("category",)

@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    """Админка продавцов: фильтр по должности, поиск по ФИО."""
    list_display = ("surname", "name", "patronymic", "position", "phone", "commissionpercent")
    list_filter = ("position",)
    search_fields = ("surname", "name")

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    """Админка автомобилей: фильтр по марке/статусу/году, поиск по VIN."""
    list_display = ("vin", "brand", "model", "year", "color", "price", "status", "supplier")
    list_filter = ("brand", "status", "year", "supplier")
    search_fields = ("vin", "brand", "model")

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    """Админка сделок: фильтр по дате/оплате/продавцу, поиск по номеру договора."""
    list_display = (
        "contractnumber", "saledate", "amount", "discount",
        "final_amount", "paymentmethod", "car", "customer", "seller",
    )
    list_filter = ("saledate", "paymentmethod", "seller")
    search_fields = ("contractnumber",)
    readonly_fields = ("final_amount",) 
    
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Админка журнала изменений (только для чтения, ведётся триггерами БД)."""
    list_display = ("logid", "table_name", "operation", "record_id", "changed_at", "changed_by")
    list_filter = ("table_name", "operation")
    readonly_fields = (
        "logid", "table_name", "operation", "record_id",
        "old_values", "new_values", "changed_at", "changed_by",
    )