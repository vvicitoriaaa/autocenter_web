from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    # Главная страница → редирект на каталог автомобилей
    path('', RedirectView.as_view(pattern_name='car_list', permanent=False), name='home'),

    # Автомобили
    path('cars/', views.CarListView.as_view(), name='car_list'),
    path('cars/create/', views.CarCreateView.as_view(), name='car_create'),
    path('cars/<int:pk>/update/', views.CarUpdateView.as_view(), name='car_update'),
    path('cars/<int:pk>/delete/', views.CarDeleteView.as_view(), name='car_delete'),

    # Сделки
    path('sales/', views.SaleListView.as_view(), name='sale_list'),
    path('sales/create/', views.SaleCreateView.as_view(), name='sale_create'),
    path('sales/<int:pk>/update/', views.SaleUpdateView.as_view(), name='sale_update'),
    path('sales/<int:pk>/delete/', views.SaleDeleteView.as_view(), name='sale_delete'),

    # Клиенты
    path('customers/', views.CustomerListView.as_view(), name='customer_list'),
    path('customers/create/', views.CustomerCreateView.as_view(), name='customer_create'),
    path('customers/<int:pk>/update/', views.CustomerUpdateView.as_view(), name='customer_update'),
    path('customers/<int:pk>/delete/', views.CustomerDeleteView.as_view(), name='customer_delete'),

    # Продавцы
    path('sellers/', views.SellerListView.as_view(), name='seller_list'),
    path('sellers/create/', views.SellerCreateView.as_view(), name='seller_create'),
    path('sellers/<int:pk>/update/', views.SellerUpdateView.as_view(), name='seller_update'),
    path('sellers/<int:pk>/delete/', views.SellerDeleteView.as_view(), name='seller_delete'),

    # Поставщики
    path('suppliers/', views.SupplierListView.as_view(), name='supplier_list'),
    path('suppliers/create/', views.SupplierCreateView.as_view(), name='supplier_create'),
    path('suppliers/<int:pk>/update/', views.SupplierUpdateView.as_view(), name='supplier_update'),
    path('suppliers/<int:pk>/delete/', views.SupplierDeleteView.as_view(), name='supplier_delete'),

    # Дашборд и отчёты
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('generate-report/', views.generate_report_view, name='generate_report'),

    # Отчёт с параметрами (отчётная система)
    path('report/', views.report_view, name='report'),
    path('report/download/txt/', views.report_download_txt, name='report_download_txt'),
    path('report/download/excel/', views.report_download_excel, name='report_download_excel'),
    path('report/download/csv/', views.report_download_csv, name='report_download_csv'),
]