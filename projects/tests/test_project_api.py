from datetime import date

from rest_framework import status
from rest_framework.test import APITestCase

from projects.models import Project, Task, TaskPriority


class ProjectApiTests(APITestCase):
    # Datos que se comparten
    @classmethod
    def setUpTestData(cls):
        cls.project = Project.objects.create(
            name="Sitio web",
            start_date=date(2026, 1, 10),
            end_date=date(2026, 3, 31),
        )

    # --- Registro -------------------------------------------------------

    # se crea un proyecto válido se queda en pending
    def test_create_project(self):
        data = {"name": "App móvil", "start_date": "2026-02-01"}

        response = self.client.post("/api/projects/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "App móvil")
        self.assertEqual(response.data["status"], "pending")
        self.assertTrue(Project.objects.filter(name="App móvil").exists())

    # no se puede crear un proyecto sin nombre.
    def test_name_is_required(self):
        response = self.client.post("/api/projects/", {"start_date": "2026-02-01"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)

    # La API rechaza una fecha de fin anterior a la fecha de inicio.
    def test_end_date_cannot_be_before_start_date(self):
        data = {"name": "Fechas mal", "start_date": "2026-02-10", "end_date": "2026-02-01"}

        response = self.client.post("/api/projects/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    # La fecha de creación la pone el servidor y ignora la que envía el cliente.
    def test_created_at_is_generated_by_the_server(self):
        data = {"name": "Otro", "start_date": "2026-02-01", "created_at": "2000-01-01T00:00:00Z"}

        response = self.client.post("/api/projects/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(response.data["created_at"].startswith("2000"))

    # --- Consulta -----------------------------------------------------------------------

    # se puede consultar un proyecto existente por su id.
    def test_retrieve_project(self):
        response = self.client.get(f"/api/projects/{self.project.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Sitio web")

    # --- Actualización ------------------------------------------------------

    def test_patch_end_date_is_validated_against_stored_start_date(self):
        response = self.client.patch(
            f"/api/projects/{self.project.id}/", {"end_date": "2026-01-01"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    # Prueba: actualizar un proyecto que no existe responde 404.
    def test_update_non_existent_project_returns_404(self):
        data = {"name": "No existe", "start_date": "2026-01-10"}

        response = self.client.put("/api/projects/999/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # --- Eliminación --------------------------------------------------------

    # Prueba: al eliminar un proyecto también se eliminan sus tareas.
    def test_delete_project_also_deletes_its_tasks(self):
        Task.objects.create(
            project=self.project,
            title="Tarea",
            assignee="Ana",
            due_date=date(2026, 2, 1),
            priority=TaskPriority.LOW,
        )

        response = self.client.delete(f"/api/projects/{self.project.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Project.objects.filter(id=self.project.id).exists())
        self.assertEqual(Task.objects.count(), 0)


    # devuelve sólo las tareas de ese proyecto.
    def test_project_tasks_returns_only_that_project_tasks(self):
        other = Project.objects.create(name="Otro", start_date=date(2026, 1, 1))
        for project, title in [(self.project, "Mía"), (other, "Ajena")]:
            Task.objects.create(
                project=project,
                title=title,
                assignee="Ana",
                due_date=date(2026, 2, 1),
                priority=TaskPriority.LOW,
            )

        response = self.client.get(f"/api/projects/{self.project.id}/tasks/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([task["title"] for task in response.data["results"]], ["Mía"])
