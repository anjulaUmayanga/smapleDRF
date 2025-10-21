from django.urls import path
from .views import UserLoginAPIView,UserProfileView,ChangePasswordAPIView
urlpatterns = [
    path('login/', UserLoginAPIView.as_view(),name='user-login'),
    path('<int:pk>/',UserProfileView.as_view(),name='user-update'),
    path('<int:pk>/change-password/', ChangePasswordAPIView.as_view(), name='change-password')
]
