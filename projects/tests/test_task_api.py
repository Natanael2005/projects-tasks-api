from datetime import date

from rest_framework import status
from rest_framework.test import APITestCase

from projects.models import Project, Task, TaskPriority, TaskStatus


class TaskApiTests(APITestCase):
    # Datos que cse comparten
    @classmethod
    def setUpTestData(cls):
        cls.project = Project.objects.create(name="Sitio web", start_date=date(2026, 1, 10))

    def valid_data(self, **changes):
        """Datos válidos para crear una tarea; cada prueba cambia lo que necesita."""
        data = {
            "project": self.project.id,
            "title": "Escribir textos",
            "assignee": "Luis",
            "due_date": "2026-02-15",
            "priority": "medium",
        }
        data.update(changes)
        return data

    # una tarea nueva empieza en "pending" aunque no se envíe el estado.
    def test_create_task_starts_as_pending(self):
        response = self.client.post("/api/tasks/", self.valid_data(), format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "pending")
        self.assertEqual(response.data["project_name"], "Sitio web")

    # no se puede crear una tarea en un proyecto que no existe.
    def test_cannot_create_task_for_non_existent_project(self):
        response = self.client.post("/api/tasks/", self.valid_data(project=999), format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["project"][0], "El proyecto con id 999 no existe.")


class TaskFilterTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.web = Project.objects.create(name="Sitio web", start_date=date(2026, 1, 10))
        cls.app = Project.objects.create(name="App", start_date=date(2026, 1, 10))
        for project, title, priority, task_status in [
            (cls.web, "A", TaskPriority.HIGH, TaskStatus.PENDING),
            (cls.web, "B", TaskPriority.LOW, TaskStatus.PENDING),
            (cls.web, "C", TaskPriority.HIGH, TaskStatus.COMPLETED),
            (cls.app, "D", TaskPriority.HIGH, TaskStatus.PENDING),
        ]:
            Task.objects.create(
                project=project,
                title=title,
                assignee="Ana",
                due_date=date(2026, 2, 1),
                priority=priority,
                status=task_status,
            )

    # los filtros por proyecto
    def test_filters_can_be_combined(self):
        url = f"/api/tasks/?project={self.web.id}&status=pending&priority=high"

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([task["title"] for task in response.data["results"]], ["A"])
