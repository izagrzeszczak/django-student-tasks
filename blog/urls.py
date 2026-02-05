from django.urls import path
from . import views

urlpatterns = [
    path("", views.post_list, name="post_list"),
    path("post/<int:id>/", views.post_detail, name="post_detail"),
    path("category/<int:id>/", views.category_posts, name="category_posts"),
]
