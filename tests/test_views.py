
import json

from django.test import TestCase
from tasks.models import Task


class TaskAPITests(TestCase):

    def test_create_task(self):
        response = self.client.post(
            '/api/tasks/create/',
            data=json.dumps({
                'title': 'Learn Jenkins',
                'description': 'Build CI/CD pipeline'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(
            Task.objects.first().title,
            'Learn Jenkins'
        )

    def test_list_tasks(self):
        Task.objects.create(title='Learn Docker')

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_complete_task(self):
        task = Task.objects.create(title='Learn GitHub Actions')

        response = self.client.post(
            f'/api/tasks/{task.id}/complete/'
        )

        self.assertEqual(response.status_code, 200)

        task.refresh_from_db()
        self.assertEqual(task.status, 'completed')

    def test_invalid_http_method(self):
        response = self.client.get('/api/tasks/create/')

        self.assertEqual(response.status_code, 405)
