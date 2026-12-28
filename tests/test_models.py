from django.test import TestCase
from tasks.models import Task


class TaskModelTests(TestCase):

    def test_create_task(self):
        task = Task.objects.create(
            title="Learn Jenkins",
            description="Build CI/CD pipeline"
        )

        self.assertEqual(task.title, "Learn Jenkins")

    def test_default_status(self):
        task = Task.objects.create(
            title="Learn Django"
        )

        self.assertEqual(task.status, "pending")

    def test_task_string_representation(self):
        task = Task.objects.create(
            title="Learn Docker"
        )

        self.assertEqual(str(task), "Learn Docker")