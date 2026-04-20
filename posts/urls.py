from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('uvmgenerator/', views.uvmgenerator, name='uvmgenerator'),
    path('generate/', views.generate),
    path('preview/', views.preview),
    path('download/', views.download_zip),
    path('ral/', views.ral, name='ral'),
    path('generate_ral/', views.ralgenerator),
]