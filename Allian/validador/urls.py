from django.urls import path
from . import views

urlpatterns = [
    path('validar-ncm/', views.validar_ncm_view, name='validar_ncm'),
    path('modelo/', views.baixar_modelo_importacao, name='modelo-importacao'),
]