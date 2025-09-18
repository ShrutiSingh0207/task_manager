from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth.models import User
from tasks.models import Task, UserProfile


class AuthTestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('user-register')
        self.login_url = reverse('user-login')
        self.user_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'testpass123'
        }

    def test_user_registration(self):
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['role'], 'regular')

    def test_user_login(self):
        self.client.post(self.register_url, self.user_data)
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)


class TaskTestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='taskuser', password='taskpass')
        UserProfile.objects.create(user=self.user, role='regular')
        login_response = self.client.post(reverse('user-login'), {'username': 'taskuser', 'password': 'taskpass'})
        self.token = login_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)

        self.task_url = reverse('task-list-create')
        self.task_data = {'title': 'Test Task', 'description': 'Task description'}

    def test_create_task(self):
        response = self.client.post(self.task_url, self.task_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Test Task')
        self.assertFalse(response.data['completed'])

    def test_get_tasks(self):
        Task.objects.create(title='Sample', description='Desc', user=self.user)
        response = self.client.get(self.task_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Pagination: check inside results
        self.assertEqual(len(response.data["results"]), 1)

    def test_get_tasks_with_filter(self):
        Task.objects.create(title='Done Task', description='Desc', user=self.user, completed=True)
        Task.objects.create(title='Pending Task', description='Desc', user=self.user, completed=False)

        response_done = self.client.get(self.task_url + '?completed=true')
        response_pending = self.client.get(self.task_url + '?completed=false')

        self.assertEqual(response_done.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response_done.data["results"]), 1)
        self.assertTrue(response_done.data["results"][0]['completed'])

        self.assertEqual(response_pending.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response_pending.data["results"]), 1)
        self.assertFalse(response_pending.data["results"][0]['completed'])

    def test_update_task(self):
        task = Task.objects.create(title='Old', description='Old Desc', user=self.user)
        url = reverse('task-detail', args=[task.id])
        response = self.client.put(url, {'title': 'Updated', 'description': 'Updated Desc', 'completed': True})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated')
        self.assertTrue(response.data['completed'])

    def test_delete_task(self):
        task = Task.objects.create(title='Delete', description='Delete Desc', user=self.user)
        url = reverse('task-detail', args=[task.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("deleted", response.data["message"].lower())
        self.assertFalse(Task.objects.filter(id=task.id).exists())

    def test_task_belongs_to_user(self):
        other_user = User.objects.create_user(username='other', password='pass')
        task = Task.objects.create(title='Other Task', description='Desc', user=other_user)
        url = reverse('task-detail', args=[task.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
