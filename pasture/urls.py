from django.urls import path
from . import views


urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("register/", views.register, name="register"),

    path("paddocks/", views.paddock_list, name="paddock_list"),

    path("paddock/add/", views.add_paddock, name="add_paddock"),

    path("paddocks/<int:paddock_id>/", views.paddock_detail, name="paddock_detail"),

    path("paddocks/<int:paddock_id>/edit/", views.edit_paddock, name="edit_paddock"),

    path("paddocks/<int:paddock_id>/delete/", views.delete_paddock, name="delete_paddock"),

    path("measurements/add/", views.add_measurement, name="add_measurement"),

    path("measurements/", views.measurement_list, name="measurement_list"),

    path("measurements/<int:pk>/edit/", views.edit_measurement, name="edit_measurement"),

    path("measurements/<int:pk>/delete/", views.delete_measurement, name="delete_measurement"),

    path("reports/", views.report, name="report"),
]
