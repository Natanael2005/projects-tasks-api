from datetime import date

from django.db import IntegrityError
from django.test import TestCase

from projects.models import Project


class ModelTests(TestCase):
    # rechaza un proyecto cuya fecha de fin es anterior a la de inicio.
    def test_database_rejects_end_date_before_start_date(self):
        with self.assertRaises(IntegrityError):
            Project.objects.create(
                name="Fechas mal",
                start_date=date(2026, 1, 10),
                end_date=date(2026, 1, 1),
            )
