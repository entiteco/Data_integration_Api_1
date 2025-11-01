from django.urls import path
from . import views

urlpatterns = [
    path("test_json_view", views.test_json_view,  name="test_json_view"),
    path("post_test", views.post_json_view, name="post_test"),
    path("products/", views.product_list_create, name="product-list-create"),
    path("products/most-expensive", views.get_most_expensive_product, name="product-most-expensive"),
    path("products/<int:pk>/", views.product_detail_view, name="product-detail"),
]