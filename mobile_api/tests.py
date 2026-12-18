from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from dashboard.models import Report
from .models import MobileSession


@override_settings(MOBILE_API_ALLOW_INSECURE_DEV=False, ALLOWED_HOSTS=['testserver'])
class MobileApiTests(TestCase):
    def setUp(self):
        cache.clear()
        User = get_user_model()
        self.user = User.objects.create_user(email='tech@example.test', username='tech', name='Ana', password='test-password-123', role='tecnicos')
        self.other = User.objects.create_user(email='other@example.test', username='other', name='Anabel', password='test-password-123', role='tecnicos')

    def post(self, name, data, **kwargs):
        return self.client.post(reverse('mobile_api:' + name), data, content_type='application/json', secure=True, **kwargs)

    def get(self, name, token=None, args=None):
        headers = {'HTTP_AUTHORIZATION': 'Bearer ' + token} if token else {}
        return self.client.get(reverse('mobile_api:' + name, args=args), secure=True, **headers)

    def login(self):
        response = self.post('login', {'username': 'tech', 'password': 'test-password-123'})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_health_and_https(self):
        self.assertEqual(self.get('health').status_code, 200)
        self.assertEqual(self.client.get(reverse('mobile_api:health')).status_code, 403)

    def test_login_invalid_and_token_storage(self):
        self.assertEqual(self.post('login', {'username': 'tech', 'password': 'wrong'}).status_code, 401)
        self.assertEqual(self.post('login', []).status_code, 400)
        tokens = self.login()
        session = MobileSession.objects.get(user=self.user)
        self.assertNotEqual(session.access_hash, tokens['access_token'])
        self.assertNotEqual(session.refresh_hash, tokens['refresh_token'])
        self.assertEqual(self.get('profile', tokens['access_token']).json()['user']['id'], self.user.pk)

    def test_refresh_rotates_and_logout_revokes(self):
        tokens = self.login()
        renewed = self.post('refresh', {'refresh_token': tokens['refresh_token']})
        self.assertEqual(renewed.status_code, 200)
        access = renewed.json()['access_token']
        self.assertEqual(self.get('profile', tokens['access_token']).status_code, 401)
        self.assertEqual(self.post('refresh', {'refresh_token': tokens['refresh_token']}).status_code, 401)
        self.assertEqual(self.post('logout', {}, HTTP_AUTHORIZATION='Bearer ' + access).status_code, 200)
        self.assertEqual(self.get('profile', access).status_code, 401)
        self.assertEqual(self.post('refresh', {'refresh_token': renewed.json()['refresh_token']}).status_code, 401)

    def test_expiry_and_password_change(self):
        tokens = self.login()
        MobileSession.objects.update(access_expires_at=timezone.now())
        self.assertEqual(self.get('profile', tokens['access_token']).status_code, 401)
        self.user.set_password('new-test-password-123')
        self.user.save()
        self.assertEqual(self.post('refresh', {'refresh_token': tokens['refresh_token']}).status_code, 401)

    def test_inactive_user_and_cookie_only(self):
        tokens = self.login()
        self.client.force_login(self.user)
        self.assertEqual(self.get('profile').status_code, 401)
        self.user.is_active = False
        self.user.save()
        self.assertEqual(self.get('profile', tokens['access_token']).status_code, 401)
        self.assertEqual(self.post('refresh', {'refresh_token': tokens['refresh_token']}).status_code, 401)

    def test_reports_isolation(self):
        mine = Report.objects.create(created_by=self.user, cliente='Mine')
        other = Report.objects.create(created_by=self.other, cliente='Other', tecnicos='Anabel')
        token = self.login()['access_token']
        self.assertEqual([row['id'] for row in self.get('reports', token).json()['results']], [mine.pk])
        self.assertEqual(self.get('report_detail', token, [other.pk]).status_code, 404)
        self.assertEqual(self.get('report_detail', token, [mine.pk]).status_code, 200)
        self.assertEqual(self.get('reports').status_code, 401)
