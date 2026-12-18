from rest_framework.routers import DefaultRouter

from projects.views import ProjectViewSet, TaskViewSet

# El router genera las rutas del CRUD y también /projects/{id}/tasks/,
# porque ProjectViewSet tiene la acción `tasks`.
router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")

urlpatterns = router.urls
