from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf.urls.static import static
from django.conf import settings
from django.http import FileResponse
import os

def favicon_view(request):
    file_path = os.path.join('/home/allian/Allian/static/img/favicon.ico')
    return FileResponse(open(file_path, 'rb'), content_type='image/x-icon')


urlpatterns = [
    path('admin/logout/', auth_views.LogoutView.as_view(next_page='/admin/login/?next=/admin/'), name='admin_logout'),
    path('admin/', admin.site.urls),
    path('', include ('empresas.urls')),
    path('conferencia/', include ('conferencia.urls')),
    path('validador/', include ('validador.urls')),
    path('membros/', include ('membros.urls')),
    path('tarefas/', include ('tarefas.urls')),
    path('os/', include ('ordem_servicos.urls')),
    path('propostas/', include ('propostas.urls')),
    path('whatsapp/', include ('whatsapp.urls')),
    path('visitas/', include ('visita.urls')),
    path('titulos/', include ('titulos.urls')),
    path('accounts/', include('contas.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('favicon.ico', favicon_view, name='favicon'),
]


urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)