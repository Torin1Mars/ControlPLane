from django.urls import path, include

from .views import WorkspaceListView, WorkspaceDetailView

urlpatterns = [
    path('', WorkspaceListView.as_view(), name = 'workspace-list'),
    path("<uuid:pk>/", WorkspaceDetailView.as_view(), name="workspace-detail"),
]