from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import CustomUser
from dashboard.models import SiteSurvey


class SiteSurveyPermissionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = CustomUser.objects.create_user(
            email='admin_site@test.com',
            username='admin_site',
            password='password123',
            name='Admin Site',
            role='admin',
        )
        self.proyectista = CustomUser.objects.create_user(
            email='proy_site@test.com',
            username='proy_site',
            password='password123',
            name='Proyectista Site',
            role='proyectistas',
        )
        self.tecnico = CustomUser.objects.create_user(
            email='tech_site@test.com',
            username='tech_site',
            password='password123',
            name='Tecnico Site',
            role='tecnicos',
        )
        self.soporte = CustomUser.objects.create_user(
            email='support_site@test.com',
            username='support_site',
            password='password123',
            name='Soporte Site',
            role='soporte_tecnico',
        )
        self.survey = SiteSurvey.objects.create(
            titulo_proyecto='Proyecto seguro',
            cliente_nombre='Cliente seguro',
            proyectista=self.proyectista.name,
            tecnico_nombre=self.tecnico.name,
            materiales_sugeridos='Camara IP',
            status=SiteSurvey.STATUS_VALIDADO,
        )

    def test_api_requires_user_access_to_survey(self):
        other_user = CustomUser.objects.create_user(
            email='other_site@test.com',
            username='other_site',
            password='password123',
            name='Usuario Externo',
            role='tecnicos',
        )
        self.client.login(email=other_user.email, password='password123')
        response = self.client.get(reverse('api.site_survey.json', args=[self.survey.id]))
        self.assertEqual(response.status_code, 404)

    def test_tecnico_cannot_delete_visible_survey(self):
        self.client.login(email=self.tecnico.email, password='password123')
        response = self.client.post(reverse('site_survey.destroy', args=[self.survey.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SiteSurvey.objects.filter(pk=self.survey.id).exists())

    def test_soporte_cannot_mark_survey_as_apto(self):
        self.client.login(email=self.soporte.email, password='password123')
        response = self.client.post(reverse('site_survey.marcarApto', args=[self.survey.id]))
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.status, SiteSurvey.STATUS_VALIDADO)

    def test_proyectista_owner_can_mark_survey_as_apto(self):
        self.survey.soporte_materiales_status = SiteSurvey.SUPPORT_STATUS_VALIDADO
        self.survey.save(update_fields=['soporte_materiales_status'])
        self.client.login(email=self.proyectista.email, password='password123')
        response = self.client.post(reverse('site_survey.marcarApto', args=[self.survey.id]))
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.status, SiteSurvey.STATUS_APTO)

    def test_changing_cotizador_notifies_chosen_cotizador(self):
        cotizador = CustomUser.objects.create_user(
            email='cotizador_assigned@test.com',
            username='cotizador_assigned',
            password='password123',
            name='Cotizador Asignado',
            role='cotizadores',
        )
        self.client.login(email=self.admin.email, password='password123')
        response = self.client.post(reverse('site_survey.update', args=[self.survey.id]), {
            'titulo_proyecto': self.survey.titulo_proyecto,
            'cliente_nombre': self.survey.cliente_nombre,
            'proyectista': self.proyectista.name,
            'tecnico_nombre': self.tecnico.name,
            'cotizador_nombre': cotizador.name,
        })
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.cotizador_nombre, cotizador.name)

        from dashboard.models import Notification
        notif = Notification.objects.filter(recipient=cotizador).first()
        self.assertIsNotNone(notif)
        self.assertIn('asignó', notif.title)
        self.assertEqual(notif.actor, self.admin)
        self.assertEqual(notif.target_id, self.survey.id)
