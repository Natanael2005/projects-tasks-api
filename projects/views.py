
# Create your views here.

from rest_framework import viewsets
from rest_framework.decorators import action

from projects.models import Project, Task
from projects.serializers import ProjectSerializer, TaskSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    """CRUD de proyectos: /api/projects/ y /api/projects/{id}/."""

    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    @action(detail=True, methods=["get"])
    def tasks(self, request, pk=None):
        """GET /api/projects/{id}/tasks/ (RF-03)."""
        project = self.get_object()  # Responde 404 si el proyecto no existe.
        # Se pagina igual que /api/tasks/ para que ambos listados respondan igual.
        page = self.paginate_queryset(project.tasks.all())
        serializer = TaskSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class TaskViewSet(viewsets.ModelViewSet):
    """CRUD de tareas: /api/tasks/ y /api/tasks/{id}/."""

    # select_related trae el proyecto en la misma consulta (se usa en project_name).
    queryset = Task.objects.select_related("project")
    serializer_class = TaskSerializer
    filterset_fields = ["project", "status", "priority"]
