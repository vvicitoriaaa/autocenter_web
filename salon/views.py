import threading
import os
import csv

from django.db.models import Sum, Count
from django.conf import settings
from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from .models import Car, Sale, Customer, Seller, Supplier, Position
from .forms import CarForm, SaleForm, CustomerForm, SellerForm, SupplierForm

# БАЗОВЫЕ КЛАССЫ 
class PaginatedListView:
    # Базовый класс для списков с пагинацией.
    def get_paginate_by(self, queryset):
        per_page = self.request.GET.get('per_page')
        if per_page in ['5', '10', '15', '20', '50']:
            return int(per_page)
        return 20  # по умолчанию 20 строк

class BusinessRequiredMixin(UserPassesTestMixin):
    # Проверка доступа: только Менеджер по продажам или Администратор БД.
    # Используется для бизнес-страниц (авто, сделки, клиенты).
    login_url = '/admin/login/'
    def test_func(self):
        return self.request.user.groups.filter(
            name__in=['Менеджер по продажам', 'Администратор БД']
        ).exists()

class AdminRequiredMixin(UserPassesTestMixin):
   # Проверка доступа: только Администратор БД.
   # Используется для справочников (продавцы, поставщики) и дашборда.
    login_url = '/admin/login/'
    def test_func(self):
        return self.request.user.groups.filter(name='Администратор БД').exists()

# АВТОМОБИЛИ
class CarListView(LoginRequiredMixin, PaginatedListView, ListView):
    model = Car
    template_name = 'salon/car_list.html'
    context_object_name = 'cars'
    login_url = '/admin/login/'

    def get_queryset(self):
        # Клиент видит только свободные авто, остальные — все.
        qs = super().get_queryset()
        # Клиент видит только автомобили в наличии
        if self.request.user.groups.filter(name='Клиент').exists():
            qs = qs.filter(status__state='В наличии')
        # Фильтры для всех
        brand = self.request.GET.get('brand')
        price_min = self.request.GET.get('price_min')
        price_max = self.request.GET.get('price_max')
        if brand:
            qs = qs.filter(brand__icontains=brand)
        if price_min:
            qs = qs.filter(price__gte=price_min)
        if price_max:
            qs = qs.filter(price__lte=price_max)
        return qs

class CarCreateView(LoginRequiredMixin, BusinessRequiredMixin, CreateView):
    """Добавление нового автомобиля."""
    model = Car
    form_class = CarForm
    template_name = 'salon/car_form.html'
    success_url = reverse_lazy('car_list')
    login_url = '/admin/login/'

class CarUpdateView(LoginRequiredMixin, BusinessRequiredMixin, UpdateView):
    """Редактирование автомобиля."""
    model = Car
    form_class = CarForm
    template_name = 'salon/car_form.html'
    success_url = reverse_lazy('car_list')
    login_url = '/admin/login/'

class CarDeleteView(LoginRequiredMixin, BusinessRequiredMixin, DeleteView):
    """Удаление автомобиля."""
    model = Car
    template_name = 'salon/car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
    login_url = '/admin/login/'

# СДЕЛКИ 
class SaleListView(LoginRequiredMixin, PaginatedListView, ListView):
    model = Sale
    template_name = 'salon/sale_list.html'
    context_object_name = 'sales'
    login_url = '/admin/login/'

    def get_queryset(self):
        # Фильтрация сделок по периоду
        qs = super().get_queryset()
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        if date_from:
            qs = qs.filter(saledate__gte=date_from)
        if date_to:
            qs = qs.filter(saledate__lte=date_to)
        return qs

class SaleCreateView(LoginRequiredMixin, BusinessRequiredMixin, CreateView):
    """Создание новой сделки."""
    model = Sale
    form_class = SaleForm
    template_name = 'salon/sale_form.html'
    success_url = reverse_lazy('sale_list')
    login_url = '/admin/login/'

class SaleUpdateView(LoginRequiredMixin, BusinessRequiredMixin, UpdateView):
    """Редактирование сделки."""
    model = Sale
    form_class = SaleForm
    template_name = 'salon/sale_form.html'
    success_url = reverse_lazy('sale_list')
    login_url = '/admin/login/'

class SaleDeleteView(LoginRequiredMixin, BusinessRequiredMixin, DeleteView):
    """Удаление сделки."""
    model = Sale
    template_name = 'salon/sale_confirm_delete.html'
    success_url = reverse_lazy('sale_list')
    login_url = '/admin/login/'

# КЛИЕНТЫ 
class CustomerListView(LoginRequiredMixin, PaginatedListView, ListView):
    model = Customer
    template_name = 'salon/customer_list.html'
    context_object_name = 'customers'
    login_url = '/admin/login/'

    def get_queryset(self):
        # Поиск клиента по фамилии.
        qs = super().get_queryset()
        surname = self.request.GET.get('surname')
        if surname:
            qs = qs.filter(surname__icontains=surname)
        return qs

class CustomerCreateView(LoginRequiredMixin, BusinessRequiredMixin, CreateView):
    """Добавление нового клиента."""
    model = Customer
    form_class = CustomerForm
    template_name = 'salon/customer_form.html'
    success_url = reverse_lazy('customer_list')
    login_url = '/admin/login/'

class CustomerUpdateView(LoginRequiredMixin, BusinessRequiredMixin, UpdateView):
    """Редактирование клиента."""
    model = Customer
    form_class = CustomerForm
    template_name = 'salon/customer_form.html'
    success_url = reverse_lazy('customer_list')
    login_url = '/admin/login/'

class CustomerDeleteView(LoginRequiredMixin, BusinessRequiredMixin, DeleteView):
    """Удаление клиента."""
    model = Customer
    template_name = 'salon/customer_confirm_delete.html'
    success_url = reverse_lazy('customer_list')
    login_url = '/admin/login/'

# ПРОДАВЦЫ 
class SellerListView(LoginRequiredMixin, PaginatedListView, ListView):
    model = Seller
    template_name = 'salon/seller_list.html'
    context_object_name = 'sellers'
    login_url = '/admin/login/'

    def get_queryset(self):
        # Фильтр по фамилии и должности
        qs = super().get_queryset()
        surname = self.request.GET.get('surname')
        position = self.request.GET.get('position')
        if surname:
            qs = qs.filter(surname__icontains=surname)
        if position:
            qs = qs.filter(position_id=position)
        return qs

    def get_context_data(self, **kwargs):
        # Передаём список должностей для выпадающего списка в шаблоне
        ctx = super().get_context_data(**kwargs)
        ctx['positions'] = Position.objects.all().order_by('name')
        return ctx

class SellerCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Добавление продавца (только Админ)."""
    model = Seller
    form_class = SellerForm
    template_name = 'salon/seller_form.html'
    success_url = reverse_lazy('seller_list')
    login_url = '/admin/login/'

class SellerUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Редактирование продавца (только Админ)."""
    model = Seller
    form_class = SellerForm
    template_name = 'salon/seller_form.html'
    success_url = reverse_lazy('seller_list')
    login_url = '/admin/login/'

class SellerDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Удаление продавца (только Админ)."""
    model = Seller
    template_name = 'salon/seller_confirm_delete.html'
    success_url = reverse_lazy('seller_list')
    login_url = '/admin/login/'

# ПОСТАВЩИКИ 
class SupplierListView(LoginRequiredMixin, PaginatedListView, ListView):
    model = Supplier
    template_name = 'salon/supplier_list.html'
    context_object_name = 'suppliers'
    login_url = '/admin/login/'

    def get_queryset(self):
        # Поиск поставщика по названию
        qs = super().get_queryset()
        name = self.request.GET.get('name')
        if name:
            qs = qs.filter(name__icontains=name)
        return qs

class SupplierCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Добавление поставщика (только Админ)."""
    model = Supplier
    form_class = SupplierForm
    template_name = 'salon/supplier_form.html'
    success_url = reverse_lazy('supplier_list')
    login_url = '/admin/login/'

class SupplierUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    """Редактирование поставщика (только Админ)."""
    model = Supplier
    form_class = SupplierForm
    template_name = 'salon/supplier_form.html'
    success_url = reverse_lazy('supplier_list')
    login_url = '/admin/login/'

class SupplierDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    """Удаление поставщика (только Админ)."""
    model = Supplier
    template_name = 'salon/supplier_confirm_delete.html'
    success_url = reverse_lazy('supplier_list')
    login_url = '/admin/login/'

# ДАШБОРД И ОТЧЁТЫ 
# переменная для статуса формирования отчёта
report_status = {"is_generating": False, "message": "Отчёт не сформирован"}

def generate_heavy_reports_thread():
    """
    Формирует 2 отчёта в отдельном потоке, чтобы не блокировать интерфейс.
    Отчёт 1: продажи по маркам и поставщикам
    Отчёт 2: выручка по продавцам и должностям
    """
    global report_status
    report_status["is_generating"] = True
    report_status["message"] = "Формирование отчётов в отдельном потоке..."
    try:
        # Отчёт 1: JOIN sale → car → supplier
        qs1 = Sale.objects.select_related('car__supplier').values(
            'car__brand', 'car__supplier__name'
        ).annotate(total_amount=Sum('amount'), total_sales=Count('saleid')).order_by('-total_amount')
        
        # Отчёт 2: JOIN sale → seller → position
        qs2 = Sale.objects.select_related('seller__position').values(
            'seller__surname', 'seller__position__name'
        ).annotate(total_revenue=Sum('amount'), total_deals=Count('saleid')).order_by('-total_revenue')
        
        # Сохраняем в файл
        report_path = os.path.join(settings.BASE_DIR, 'reports_hard_copy.txt')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\nОТЧЁТ 1: Продажи по маркам и поставщикам\n" + "=" * 60 + "\n")
            for item in qs1:
                f.write(f"Марка: {item['car__brand']:<20} | Поставщик: {item['car__supplier__name']:<25} | Сумма: {float(item['total_amount'] or 0):>12,.2f} ₽ | Сделок: {item['total_sales']}\n")
            f.write("\n" + "=" * 60 + "\nОТЧЁТ 2: Выручка по продавцам и должностям\n" + "=" * 60 + "\n")
            for item in qs2:
                f.write(f"Продавец: {item['seller__surname']:<20} | Должность: {item['seller__position__name']:<25} | Выручка: {float(item['total_revenue'] or 0):>12,.2f} ₽ | Сделок: {item['total_deals']}\n")
        report_status["message"] = "✅ Отчёты сохранены в reports_hard_copy.txt"
    except Exception as e:
        report_status["message"] = f"❌ Ошибка: {e}"
    finally:
        report_status["is_generating"] = False

def _admin_required(request):
    """Проверка: только Администратор БД имеет доступ."""
    if not request.user.is_authenticated:
        raise PermissionDenied("Требуется авторизация")
    if not request.user.groups.filter(name='Администратор БД').exists():
        raise PermissionDenied("Доступ только для Администраторов БД")

def dashboard_view(request):
    """
    Дашборд с KPI и графиками.
    Фильтры: период и марка автомобиля.
    """
    _admin_required(request)
    sales_qs = Sale.objects.all()
    
    # Применяем фильтры
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    brand = request.GET.get('brand')
    if date_from:
        sales_qs = sales_qs.filter(saledate__gte=date_from)
    if date_to:
        sales_qs = sales_qs.filter(saledate__lte=date_to)
    if brand:
        sales_qs = sales_qs.filter(car__brand__icontains=brand)

    # KPI-показатели
    total_revenue = sales_qs.aggregate(total=Sum('amount'))['total'] or 0
    total_sales_count = sales_qs.count()
    avg_check = total_revenue / total_sales_count if total_sales_count else 0

    # Данные для графика: топ-5 марок
    sales_by_brand = Car.objects.filter(sale__in=sales_qs).values('brand').annotate(count=Count('sale')).order_by('-count')[:5]
    brands = [i['brand'] for i in sales_by_brand]
    brand_counts = [i['count'] for i in sales_by_brand]

    # Данные для графика: способы оплаты
    payment_methods = sales_qs.values('paymentmethod__paymenttype').annotate(count=Count('saleid'))
    pm_labels = [i['paymentmethod__paymenttype'] for i in payment_methods]
    pm_data = [i['count'] for i in payment_methods]

    # Данные для графика: топ-5 продавцов
    top_sellers = sales_qs.values('seller__surname').annotate(revenue=Sum('amount')).order_by('-revenue')[:5]
    seller_names = [i['seller__surname'] for i in top_sellers]
    seller_revenues = [float(i['revenue']) for i in top_sellers]

    # Последние 10 сделок для таблицы
    recent_sales = sales_qs.select_related('car', 'customer', 'seller').order_by('-saledate')[:10]

    return render(request, 'salon/dashboard.html', {
        'total_revenue': total_revenue, 'total_sales_count': total_sales_count, 'avg_check': avg_check,
        'brands': brands, 'brand_counts': brand_counts,
        'pm_labels': pm_labels, 'pm_data': pm_data,
        'seller_names': seller_names, 'seller_revenues': seller_revenues,
        'recent_sales': recent_sales, 'report_status': report_status,
    })

def generate_report_view(request):
    """Запускает формирование отчётов в фоне и возвращает на дашборд."""
    _admin_required(request)
    if not report_status["is_generating"]:
        threading.Thread(target=generate_heavy_reports_thread, daemon=True).start()
    return redirect('dashboard')

def _apply_report_filters(qs, request):
    """Применяет фильтры отчёта: даты, марка, продавец."""
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    brand = request.GET.get('brand')
    seller = request.GET.get('seller')
    if date_from:
        qs = qs.filter(saledate__gte=date_from)
    if date_to:
        qs = qs.filter(saledate__lte=date_to)
    if brand:
        qs = qs.filter(car__brand__icontains=brand)
    if seller:
        qs = qs.filter(seller__surname__icontains=seller)
    return qs

def report_view(request):
    """Отчёт по продажам. Показывает ВСЕ найденные записи с фильтрами."""
    _admin_required(request)
    qs = Sale.objects.select_related('car__supplier', 'seller', 'customer', 'paymentmethod')
    qs = _apply_report_filters(qs, request)
    total_count = qs.count()
    total_sum = qs.aggregate(s=Sum('amount'))['s'] or 0
    qs = qs.order_by('-saledate')
    return render(request, 'salon/report.html', {
        'sales': qs,
        'total': total_sum,
        'total_count': total_count,
    })

def report_download_txt(request):
    """Скачать отчёт в формате TXT (твёрдая копия)."""
    _admin_required(request)
    qs = Sale.objects.select_related('car__supplier', 'seller')
    qs = _apply_report_filters(qs, request).order_by('-saledate')
    
    lines = ["ОТЧЁТ ПО ПРОДАЖАМ", "=" * 110, ""]
    for label, key in [("Дата с", 'date_from'), ("Дата по", 'date_to'), ("Марка", 'brand'), ("Продавец", 'seller')]:
        val = request.GET.get(key)
        if val:
            lines.append(f"{label}: {val}")
    lines += ["", f"{'Договор':<15} {'Дата':<12} {'Марка':<15} {'Поставщик':<25} {'Продавец':<25} {'Сумма':>12}", "-" * 110]
    
    total = 0
    for s in qs:
        lines.append(f"{s.contractnumber:<15} {str(s.saledate):<12} {s.car.brand:<15} {s.car.supplier.name:<25} {s.seller.full_name:<25} {float(s.amount):>12,.2f}")
        total += float(s.amount)
    lines += ["-" * 110, f"ИТОГО: {total:,.2f} ₽", f"Записей: {qs.count()}"]
    
    resp = HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')
    resp['Content-Disposition'] = 'attachment; filename="report_sales.txt"'
    return resp

def report_download_excel(request):
    """Скачать отчёт в формате Excel с помощью библиотеки openpyxl."""
    _admin_required(request)
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

    qs = Sale.objects.select_related('car__supplier', 'seller', 'customer', 'paymentmethod')
    qs = _apply_report_filters(qs, request).order_by('-saledate')

    wb = Workbook()
    ws = wb.active
    ws.title = "Продажи"

    # Заголовки таблицы
    headers = ['№ договора', 'Дата', 'Марка', 'Модель', 'Поставщик', 'Продавец', 'Клиент', 'Способ оплаты', 'Сумма, ₽', 'Скидка, ₽', 'Итого, ₽']
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border

    # Заполняем данными
    row_num = 2
    total = 0
    for s in qs:
        final = float(s.amount) - float(s.discount or 0)
        total += float(s.amount)
        row = [s.contractnumber, s.saledate.strftime('%d.%m.%Y') if s.saledate else '', s.car.brand, s.car.model, s.car.supplier.name, s.seller.full_name, s.customer.full_name, s.paymentmethod.paymenttype, float(s.amount), float(s.discount or 0), final]
        for col, val in enumerate(row, 1):
            cell = ws.cell(row=row_num, column=col, value=val)
            cell.border = thin_border
            if col in (9, 10, 11):
                cell.number_format = '#,##0.00'
        row_num += 1

    # Итоговая строка
    ws.cell(row=row_num, column=8, value="ИТОГО:").font = Font(bold=True)
    ws.cell(row=row_num, column=9, value=total).font = Font(bold=True)
    ws.cell(row=row_num, column=9).number_format = '#,##0.00'
    ws.cell(row=row_num + 1, column=8, value=f"Записей: {qs.count()}").font = Font(bold=True)

    # Автоширина колонок
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 2

    resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    resp['Content-Disposition'] = 'attachment; filename="report_sales.xlsx"'
    wb.save(resp)
    return resp

def report_download_csv(request):
    """Скачать отчёт в формате CSV."""
    _admin_required(request)
    qs = Sale.objects.select_related('car__supplier', 'seller', 'customer', 'paymentmethod')
    qs = _apply_report_filters(qs, request).order_by('-saledate')
    
    resp = HttpResponse(content_type='text/csv; charset=utf-8')
    resp['Content-Disposition'] = 'attachment; filename="report_sales.csv"'
    resp.write('\ufeff')  # BOM для корректного отображения кириллицы в Excel
    
    writer = csv.writer(resp, delimiter=';')
    writer.writerow(['№ договора', 'Дата', 'Марка', 'Модель', 'Поставщик', 'Продавец', 'Клиент', 'Способ оплаты', 'Сумма', 'Скидка', 'Итого'])
    
    total = 0
    for s in qs:
        final = float(s.amount) - float(s.discount or 0)
        total += float(s.amount)
        writer.writerow([s.contractnumber, s.saledate.strftime('%d.%m.%Y') if s.saledate else '', s.car.brand, s.car.model, s.car.supplier.name, s.seller.full_name, s.customer.full_name, s.paymentmethod.paymenttype, float(s.amount), float(s.discount or 0), final])
    
    writer.writerow([])
    writer.writerow(['ИТОГО:', '', '', '', '', '', '', '', total, '', ''])
    writer.writerow([f'Записей: {qs.count()}'])
    
    return resp