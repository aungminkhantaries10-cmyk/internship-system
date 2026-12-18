from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse

from internships.models import InternshipRequest


User = get_user_model()


class Lab05ChallengeTests(TestCase):
    def setUp(self):
        self.student_group = Group.objects.create(name='Student')
        self.lecturer_group = Group.objects.create(name='Lecturer')
        self.admin_group = Group.objects.create(name='Admin')

        self.student = User.objects.create_user(
            username='student',
            email='student@example.com',
            password='Valid-password-123',
            student_id='S123',
            faculty='Computing',
        )
        self.student.groups.add(self.student_group)
        self.lecturer = User.objects.create_user(
            username='lecturer',
            password='Valid-password-123',
        )
        self.lecturer.groups.add(self.lecturer_group)
        self.admin = User.objects.create_user(
            username='group-admin',
            password='Valid-password-123',
        )
        self.admin.groups.add(self.admin_group)

    def test_registration_assigns_student_group_and_logs_user_in(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'new-student',
                'email': 'new@example.com',
                'student_id': 'S456',
                'faculty': 'Engineering',
                'password1': 'Valid-password-123',
                'password2': 'Valid-password-123',
            },
        )

        new_user = User.objects.get(username='new-student')
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(new_user.groups.filter(name='Student').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_profile_displays_user_details_and_role(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse('profile'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['username'], 'student')
        self.assertEqual(response.context['email'], 'student@example.com')
        self.assertEqual(response.context['student_id'], 'S123')
        self.assertEqual(response.context['faculty'], 'Computing')
        self.assertEqual(response.context['role'], 'Student')

    def test_student_can_submit_request_and_dashboard_context_is_role_aware(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse('dashboard'),
            {'company_name': 'Example Co', 'position': 'Intern'},
        )

        self.assertRedirects(response, reverse('dashboard'))
        internship_request = InternshipRequest.objects.get(student=self.student)
        self.assertEqual(internship_request.status, 'Pending')

        response = self.client.get(reverse('dashboard'))
        self.assertTrue(response.context['is_student'])
        self.assertFalse(response.context['is_lecturer'])
        self.assertFalse(response.context['is_admin'])
        self.assertIn(internship_request, response.context['my_requests'])
        self.assertEqual(response.context['review_queue'], [])
        self.assertEqual(response.context['all_users'], [])

    def test_request_status_updates_require_lecturer_or_admin_and_post(self):
        internship_request = InternshipRequest.objects.create(
            student=self.student,
            company_name='Example Co',
            position='Intern',
        )
        update_url = reverse(
            'update_request_status',
            args=[internship_request.pk, 'Approved'],
        )

        self.client.force_login(self.student)
        self.assertEqual(self.client.post(update_url).status_code, 403)
        internship_request.refresh_from_db()
        self.assertEqual(internship_request.status, 'Pending')

        self.client.force_login(self.lecturer)
        dashboard_response = self.client.get(reverse('dashboard'))
        self.assertTrue(dashboard_response.context['is_lecturer'])
        self.assertContains(dashboard_response, 'Approve')
        self.assertContains(dashboard_response, 'csrfmiddlewaretoken')

        self.assertEqual(self.client.get(update_url).status_code, 405)
        self.assertEqual(self.client.post(update_url).status_code, 302)
        internship_request.refresh_from_db()
        self.assertEqual(internship_request.status, 'Approved')

        self.client.force_login(self.admin)
        rejected_url = reverse(
            'update_request_status',
            args=[internship_request.pk, 'Rejected'],
        )
        self.assertEqual(self.client.post(rejected_url).status_code, 302)
        internship_request.refresh_from_db()
        self.assertEqual(internship_request.status, 'Rejected')

    def test_lecturer_dashboard_denies_non_lecturer_and_allows_lecturer(self):
        self.client.force_login(self.student)
        self.assertEqual(
            self.client.get(reverse('lecturer_dashboard')).status_code,
            403,
        )

        self.client.force_login(self.lecturer)
        self.assertEqual(
            self.client.get(reverse('lecturer_dashboard')).status_code,
            200,
        )

        self.lecturer.groups.clear()
        self.lecturer.is_superuser = True
        self.lecturer.save()
        self.assertEqual(
            self.client.get(reverse('lecturer_dashboard')).status_code,
            200,
        )

# Create your tests here.
