from django.db import models
from django.db.models import F, Q

# Create your models here.


class ProjectStatus(models.TextChoices):
    PENDING = "pending", "Pendiente"
    IN_PROGRESS = "in_progress", "En progreso"
    COMPLETED = "completed", "Completado"


class TaskStatus(models.TextChoices):
    PENDING = "pending", "Pendiente"
    IN_PROGRESS = "in_progress", "En progreso"
    COMPLETED = "completed", "Completada"


class TaskPriority(models.TextChoices):
    LOW = "low", "Baja"
    MEDIUM = "medium", "Media"
    HIGH = "high", "Alta"


class Project(models.Model):
    name = models.CharField("nombre", max_length=150)
    description = models.TextField("descripción", blank=True)
    start_date = models.DateField("fecha de inicio")
    end_date = models.DateField(
        "fecha de finalización",
        null=True,
        blank=True,
        help_text="Opcional. No puede ser anterior a la fecha de inicio.",
    )
    status = models.CharField(
        "estado",
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.PENDING,
    )
    created_at = models.DateTimeField("fecha de creación", auto_now_add=True)
    updated_at = models.DateTimeField("fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "proyecto"
        verbose_name_plural = "proyectos"
        ordering = ["-created_at", "-id"]
        constraints = [
            # Regla de negocio 7 garantizada también a nivel de base de datos.
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=F("start_date")),
                name="project_end_date_gte_start_date",
                violation_error_message=(
                    "La fecha de finalización no puede ser anterior a la fecha de inicio."
                ),
            ),
        ]

    def __str__(self):
        return self.name


class Task(models.Model):
    project = models.ForeignKey(
        Project,
        verbose_name="proyecto",
        # Al eliminar un proyecto se eliminan también sus tareas (RF-05).
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    title = models.CharField("título", max_length=200)
    description = models.TextField("descripción", blank=True)
    assignee = models.CharField(
        "responsable",
        max_length=150,
        help_text="Nombre de la persona responsable de la tarea.",
    )
    due_date = models.DateField("fecha límite")
    priority = models.CharField("prioridad", max_length=10, choices=TaskPriority.choices)
    status = models.CharField(
        "estado",
        max_length=20,
        choices=TaskStatus.choices,
        # El estado inicial de una tarea es Pendiente.
        default=TaskStatus.PENDING,
    )
    created_at = models.DateTimeField("fecha de creación", auto_now_add=True)
    updated_at = models.DateTimeField("fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "tarea"
        verbose_name_plural = "tareas"
        ordering = ["due_date", "id"]

    def __str__(self):
        return self.title
