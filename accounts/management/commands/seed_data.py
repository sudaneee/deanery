"""
Management command to seed initial data for development/testing.
Creates demo users, departments, memos, workflows, tasks, and meetings.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random


DEPARTMENTS = [
    ('Civil Engineering', 'CE'),
    ('Electrical Engineering', 'EE'),
    ('Mechanical Engineering', 'ME'),
    ('Computer Science', 'CS'),
    ('Chemical Engineering', 'CHE'),
    ('Industrial Engineering', 'IE'),
    ('Environmental Engineering', 'ENV'),
    ('Petroleum Engineering', 'PET'),
    ('Agricultural Engineering', 'AGR'),
    ('Biomedical Engineering', 'BME'),
]

MEMO_TITLES = [
    ('Staff Duty Roster for Second Semester', 'urgent'),
    ('Upcoming Faculty Board Meeting Notice', 'important'),
    ('Research Grant Application Deadline Reminder', 'normal'),
    ('New Academic Calendar Distribution', 'important'),
    ('Workshop on Research Ethics Invitation', 'normal'),
    ('Equipment Maintenance Schedule', 'normal'),
    ('Student Complaint Resolution Procedure Update', 'important'),
    ('New Admission Guidelines 2026/2027', 'urgent'),
]


class Command(BaseCommand):
    help = 'Seed the database with demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Seeding database...'))
        from accounts.models import CustomUser
        from departments.models import Department
        from memos.models import Memo, MemoCategory
        from workflows.models import WorkflowRequest, WorkflowStep
        from tasks.models import Task
        from meetings.models import Meeting, MeetingAttendance
        from notifications.models import Notification
        from documents.models import DocumentCategory

        # Create departments first
        self.stdout.write('Creating departments...')
        depts = []
        for name, code in DEPARTMENTS:
            dept, _ = Department.objects.get_or_create(code=code, defaults={
                'name': name,
                'description': f'Department of {name} at the Faculty of Engineering.',
                'location': f'Block {code[0]}, Engineering Building',
                'established_year': random.randint(1970, 2000),
            })
            depts.append(dept)

        # Create admin/superuser
        self.stdout.write('Creating admin user...')
        admin, created = CustomUser.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@faculty.edu', 'first_name': 'System', 'last_name': 'Administrator',
                'role': 'super_admin', 'is_staff': True, 'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()

        # Create Dean
        self.stdout.write('Creating dean...')
        dean, created = CustomUser.objects.update_or_create(
            username='dean',
            defaults={
                'email': 'dean@faculty.edu',
                'first_name': 'Prof. J. M.',
                'last_name': 'Kaura',
                'role': 'dean',
                'phone': '+234-801-000-0001',
            }
        )
        if created:
            dean.set_password('admin123')
            dean.save()

        # Create Deputy Dean
        deputy, created = CustomUser.objects.update_or_create(
            username='deputy',
            defaults={
                'email': 'deputy@faculty.edu',
                'first_name': 'Dr. Muktar',
                'last_name': 'Bello',
                'role': 'deputy_dean',
                'phone': '+234-801-000-0002',
            }
        )
        if created:
            deputy.set_password('admin123')
            deputy.save()

        # Create Assistant Dean
        assistant, created = CustomUser.objects.update_or_create(
            username='assistant',
            defaults={
                'email': 'assistant@faculty.edu',
                'first_name': 'Dr. Muhammad Mujahid',
                'last_name': 'Muhammad',
                'role': 'assistant_dean',
                'phone': '+234-801-000-0003',
            }
        )
        if created:
            assistant.set_password('admin123')
            assistant.save()

        # Create Faculty Officer
        officer, created = CustomUser.objects.update_or_create(
            username='officer',
            defaults={
                'email': 'officer@faculty.edu',
                'first_name': 'Mal. Ibrahim',
                'last_name': 'Mohammed',
                'role': 'faculty_officer',
                'phone': '+234-801-000-0004',
            }
        )
        if created:
            officer.set_password('admin123')
            officer.save()

        # Create HODs for each department
        # Index 0 = Civil Engineering (CE), matches DEPARTMENTS list order
        self.stdout.write('Creating HODs...')
        hod_names = [
            ('Dr. B. H.', 'Sada'),          # Civil Engineering
            ('Dr. Fatima', 'Bello'),         # Electrical Engineering
            ('Dr. Emeka', 'Obi'),            # Mechanical Engineering
            ('Dr. Aisha', 'Garba'),          # Computer Science
            ('Dr. Tunde', 'Adeyemi'),        # Chemical Engineering
            ('Dr. Chioma', 'Okeke'),         # Industrial Engineering
            ('Dr. Usman', 'Yusuf'),          # Environmental Engineering
            ('Dr. Grace', 'Uba'),            # Petroleum Engineering
            ('Dr. Biodun', 'Akinwande'),     # Agricultural Engineering
            ('Dr. Cynthia', 'Nwachukwu'),   # Biomedical Engineering
        ]
        hods = []
        for i, (dept, (fname, lname)) in enumerate(zip(depts, hod_names)):
            hod, created = CustomUser.objects.update_or_create(
                username=f'hod{i+1}',
                defaults={
                    'email': f'hod{i+1}@faculty.edu',
                    'first_name': fname,
                    'last_name': lname,
                    'role': 'hod',
                    'department': dept,
                    'phone': f'+234-801-000-{i+10:04d}',
                }
            )
            if created:
                hod.set_password('admin123')
                hod.save()
            # Assign HOD to department
            dept.hod = hod
            dept.save(update_fields=['hod'])
            hods.append(hod)

        # Create Memo Categories
        cats = ['Academic', 'Administrative', 'Financial', 'Infrastructure', 'HR', 'Research']
        memo_cats = []
        for cat in cats:
            mc, _ = MemoCategory.objects.get_or_create(name=cat)
            memo_cats.append(mc)

        # Create Document Categories
        doc_cats = ['Reports', 'Policies', 'Forms', 'Research Papers', 'Presentations', 'Minutes']
        for dc in doc_cats:
            DocumentCategory.objects.get_or_create(name=dc)

        # Create Memos
        self.stdout.write('Creating memos...')
        for i, (title, priority) in enumerate(MEMO_TITLES):
            if Memo.objects.filter(title=title).exists():
                continue
            memo = Memo.objects.create(
                title=title,
                content=f"""Dear Heads of Departments,

I write on behalf of the Dean's Office to inform all concerned parties of the following:

{title}

Please ensure compliance with the guidelines as outlined. All departments are expected to implement the directives contained herein without delay.

For further inquiries, kindly contact the Faculty Office during working hours.

Thank you for your cooperation.

Signed,
The Dean's Office
Faculty of Engineering""",
                created_by=dean,
                priority=priority,
                status='sent',
                sent_at=timezone.now() - timedelta(days=random.randint(1, 30)),
                category=memo_cats[i % len(memo_cats)],
                requires_acknowledgement=True,
            )
            # Add recipient departments
            memo.recipient_departments.set(random.sample(depts, k=random.randint(3, 8)))
            memo.save()

        # Create Workflow Requests
        self.stdout.write('Creating workflow requests...')
        wf_types = ['leave', 'procurement', 'report', 'budget', 'staff']
        wf_titles = [
            'Annual Leave Application - First Semester',
            'Procurement of Laboratory Equipment',
            'Departmental Performance Report Q1',
            'Budget Allocation Request for Research Lab',
            'New Faculty Staff Recruitment Request',
            'Software License Renewal Request',
            'Student Industrial Training Coordination',
        ]
        statuses = ['pending', 'under_review', 'approved', 'rejected', 'returned']
        for i, title in enumerate(wf_titles):
            if WorkflowRequest.objects.filter(title=title).exists():
                continue
            hod = hods[i % len(hods)]
            status = statuses[i % len(statuses)]
            wf = WorkflowRequest.objects.create(
                title=title,
                request_type=wf_types[i % len(wf_types)],
                description=f'This is a formal request for {title.lower()}. Details and supporting documents are attached. Please review and approve at your earliest convenience.',
                submitted_by=hod,
                department=hod.department,
                status=status,
                priority='normal',
            )
            # Create workflow steps
            step_configs = [
                (1, 'Assistant Dean Review', 'assistant_dean', assistant),
                (2, 'Deputy Dean Review', 'deputy_dean', deputy),
                (3, 'Dean Final Approval', 'dean', dean),
            ]
            for order, name, role, approver in step_configs:
                step_status = 'pending'
                if status == 'approved':
                    step_status = 'approved'
                elif status == 'rejected' and order <= 2:
                    step_status = 'approved'
                elif status == 'rejected' and order == 3:
                    step_status = 'rejected'
                WorkflowStep.objects.get_or_create(
                    workflow=wf, step_order=order,
                    defaults={'step_name': name, 'approver': approver, 'approver_role': role, 'status': step_status}
                )

        # Create Tasks
        self.stdout.write('Creating tasks...')
        task_titles = [
            'Prepare Departmental Report for Next Semester',
            'Review and Update Course Curriculum',
            'Organize Department Seminar Series',
            'Compile Staff Research Publications List',
            'Update Laboratory Safety Procedures',
        ]
        task_statuses = ['pending', 'in_progress', 'completed', 'pending', 'in_progress']
        for i, (title, t_status) in enumerate(zip(task_titles, task_statuses)):
            if Task.objects.filter(title=title).exists():
                continue
            Task.objects.create(
                title=title,
                description=f'Please complete the task: {title}. Ensure all required documentation is submitted by the deadline.',
                assigned_by=assistant,
                assigned_to=hods[i % len(hods)],
                department=hods[i % len(hods)].department,
                priority=random.choice(['high', 'medium', 'low']),
                status=t_status,
                deadline=timezone.now() + timedelta(days=random.randint(7, 60)),
                progress_percentage=100 if t_status == 'completed' else random.randint(0, 80),
            )

        # Create Meetings
        self.stdout.write('Creating meetings...')
        meeting_titles = [
            'Monthly Faculty Board Meeting',
            'HOD Coordination Meeting - Semester Planning',
            'Research Committee Meeting',
            'Student Affairs Coordination',
        ]
        for i, title in enumerate(meeting_titles):
            if Meeting.objects.filter(title=title).exists():
                continue
            from meetings.models import Meeting, MeetingAttendance
            meeting = Meeting.objects.create(
                title=title,
                organizer=dean,
                meeting_date=(timezone.now() + timedelta(days=random.randint(3, 30))).date(),
                start_time='10:00',
                end_time='12:00',
                location=f'Dean\'s Conference Room, Block A',
                agenda=f'1. Opening Prayer\n2. Confirmation of Minutes\n3. {title}\n4. Any Other Business\n5. Closing',
                status='scheduled',
            )
            # Invite all HODs
            for hod in hods[:5]:
                MeetingAttendance.objects.get_or_create(meeting=meeting, user=hod, defaults={'status': 'invited'})

        # Create Notifications
        self.stdout.write('Creating notifications...')
        for hod in hods[:3]:
            Notification.objects.get_or_create(
                recipient=hod,
                title='Welcome to the Faculty Deanery System',
                defaults={
                    'message': 'Your account has been set up. Please review pending memos and tasks.',
                    'notification_type': 'system',
                    'link': '/dashboard/',
                }
            )

        self.stdout.write(self.style.SUCCESS(
            '\nSeed data created successfully!\n'
            '--- Demo Credentials ---\n'
            '  Admin:           admin / admin123\n'
            '  Dean:            dean / admin123\n'
            '  Deputy Dean:     deputy / admin123\n'
            '  Assistant Dean:  assistant / admin123\n'
            '  Faculty Officer: officer / admin123\n'
            '  HOD 1-10:        hod1-hod10 / admin123\n'
            '------------------------'
        ))
