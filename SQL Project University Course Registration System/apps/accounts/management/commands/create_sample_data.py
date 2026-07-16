"""
Management command to populate the database with sample data.
Run: python manage.py create_sample_data
"""
from django.core.management.base import BaseCommand
from apps.accounts.models import User, StudentProfile, FacultyProfile
from apps.courses.models import Course


class Command(BaseCommand):
    help = 'Create sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@university.edu', 'admin123')
            admin.role = 'admin'
            admin.first_name = 'System'
            admin.last_name = 'Admin'
            admin.save()
            self.stdout.write(self.style.SUCCESS('  Created admin user (username: admin, password: admin123)'))

        # Faculty user
        if not User.objects.filter(username='faculty1').exists():
            faculty_user = User.objects.create_user('faculty1', 'faculty@university.edu', 'faculty123')
            faculty_user.role = 'faculty'
            faculty_user.first_name = 'Dr. Rahman'
            faculty_user.last_name = 'Ahmed'
            faculty_user.save()
            faculty = FacultyProfile.objects.create(
                user=faculty_user,
                faculty_id='FAC-001',
                department='Computer Science',
                designation='Associate Professor',
                specialization='Networks & Security'
            )
            self.stdout.write(self.style.SUCCESS('  Created faculty user (username: faculty1, password: faculty123)'))
        else:
            faculty = FacultyProfile.objects.get(user__username='faculty1')

        # Student user
        if not User.objects.filter(username='student1').exists():
            student_user = User.objects.create_user('student1', 'student@university.edu', 'student123')
            student_user.role = 'student'
            student_user.first_name = 'Joy'
            student_user.last_name = 'Ahmed'
            student_user.save()
            StudentProfile.objects.create(
                user=student_user,
                student_id='2021-CSE-001',
                department='Computer Science',
                semester=5,
                max_credit_limit=18,
            )
            self.stdout.write(self.style.SUCCESS('  Created student user (username: student1, password: student123)'))

        # Sample courses
        courses_data = [
            {'course_code': 'CSE-301', 'title': 'Data Communication & Networks', 'credit_hours': 3, 'fee_per_credit': 1500, 'department': 'Computer Science', 'semester': 5, 'schedule': 'Sun/Tue 9:00-10:30 AM', 'room': 'Lab-3'},
            {'course_code': 'CSE-302', 'title': 'Compiler Design', 'credit_hours': 3, 'fee_per_credit': 1500, 'department': 'Computer Science', 'semester': 5, 'schedule': 'Mon/Wed 11:00-12:30 PM', 'room': 'Room-201'},
            {'course_code': 'CSE-303', 'title': 'Numerical Methods', 'credit_hours': 3, 'fee_per_credit': 1500, 'department': 'Computer Science', 'semester': 5, 'schedule': 'Sat/Mon 2:00-3:30 PM', 'room': 'Room-305'},
            {'course_code': 'CSE-304', 'title': 'Computer Architecture & Organization', 'credit_hours': 3, 'fee_per_credit': 1500, 'department': 'Computer Science', 'semester': 5, 'schedule': 'Tue/Thu 9:00-10:30 AM', 'room': 'Lab-2'},
            {'course_code': 'CSE-305', 'title': 'Database Systems', 'credit_hours': 3, 'fee_per_credit': 1500, 'department': 'Computer Science', 'semester': 5, 'schedule': 'Wed/Thu 11:00-12:30 PM', 'room': 'Room-102'},
            {'course_code': 'CSE-401', 'title': 'Artificial Intelligence', 'credit_hours': 3, 'fee_per_credit': 2000, 'department': 'Computer Science', 'semester': 7, 'schedule': 'Sun/Tue 2:00-3:30 PM', 'room': 'Room-401'},
            {'course_code': 'MAT-201', 'title': 'Discrete Mathematics', 'credit_hours': 3, 'fee_per_credit': 1200, 'department': 'Mathematics', 'semester': 3, 'schedule': 'Mon/Wed 9:00-10:30 AM', 'room': 'Room-105'},
        ]

        for cd in courses_data:
            if not Course.objects.filter(course_code=cd['course_code']).exists():
                Course.objects.create(instructor=faculty, **cd)

        self.stdout.write(self.style.SUCCESS(f'  Created {len(courses_data)} sample courses'))
        self.stdout.write(self.style.SUCCESS('\nSample data created successfully!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Admin   → username: admin     / password: admin123')
        self.stdout.write('  Faculty → username: faculty1  / password: faculty123')
        self.stdout.write('  Student → username: student1  / password: student123')
