from django.urls import path

from . import views

app_name = 'polls'
urlpatterns = [
    path('', views.index, name='index'),
    path('create/', views.create_poll, name='create_poll'),
    path('<int:question_id>/', views.detail, name='detail'),
    path('<int:question_id>/results/', views.results, name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
    path('<int:question_id>/edit/', views.edit_poll, name='edit_poll'),
    path('<int:question_id>/delete/', views.delete_poll, name='delete_poll'),
    path('search/', views.search, name='search')
]