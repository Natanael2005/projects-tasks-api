from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.decorators import action

from projects.models import Project, Task
from projects.serializers import ProjectSerializer, TaskSerializer

#Errores reutilizables.
ERROR_400 = OpenApiResponse(description="Datos inválidos. La respuesta indica qué campo falló.")
ERROR_404 = OpenApiResponse(description="No existe un registro con ese id.")


@extend_schema_view(
    list=extend_schema(summary="Listar proyectos"),
    create=extend_schema(
        summary="Crear un proyecto",
        responses={201: ProjectSerializer, 400: ERROR_400},
    ),
    retrieve=extend_schema(
        summary="Consultar un proyecto",
        responses={200: ProjectSerializer, 404: ERROR_404},
    ),
    update=extend_schema(
        summary="Actualizar un proyecto",
        responses={200: ProjectSerializer, 400: ERROR_400, 404: ERROR_404},
    ),
    partial_update=extend_schema(
        summary="Actualizar parcialmente un proyecto",
        responses={200: ProjectSerializer, 400: ERROR_400, 404: ERROR_404},
    ),
    destroy=extend_schema(
        summary="Eliminar un proyecto y todas sus tareas",
        responses={204: None, 404: ERROR_404},
    ),
)
class ProjectViewSet(viewsets.ModelViewSet):
    """CRUD de proyectos: /api/projects/ y /api/projects/{id}/."""

    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    @extend_schema(
        summary="Listar las tareas de un proyecto",
        responses={200: TaskSerializer(many=True), 404: ERROR_404},
    )
    @action(detail=True, methods=["get"])
    def tasks(self, request, pk=None):
        """GET /api/projects/{id}/tasks/ (RF-03)."""
        project = self.get_object()  # 404 si el proyecto no existe.
        page = self.paginate_queryset(project.tasks.all())
        serializer = TaskSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary="Listar tareas",
        description="Filtros combinables: `?project=1&status=pending&priority=high`.",
    ),
    create=extend_schema(
        summary="Crear una tarea",
        responses={201: TaskSerializer, 400: ERROR_400},
    ),
    retrieve=extend_schema(
        summary="Consultar una tarea",
        responses={200: TaskSerializer, 404: ERROR_404},
    ),
    update=extend_schema(
        summary="Actualizar una tarea",
        responses={200: TaskSerializer, 400: ERROR_400, 404: ERROR_404},
    ),
    partial_update=extend_schema(
        summary="Actualizar parcialmente una tarea",
        responses={200: TaskSerializer, 400: ERROR_400, 404: ERROR_404},
    ),
    destroy=extend_schema(
        summary="Eliminar una tarea",
        responses={204: None, 404: ERROR_404},
    ),
)
class TaskViewSet(viewsets.ModelViewSet):
    """CRUD de tareas: /api/tasks/ y /api/tasks/{id}/."""

    queryset = Task.objects.select_related("project")
    serializer_class = TaskSerializer
    filterset_fields = ["project", "status", "priority"]
