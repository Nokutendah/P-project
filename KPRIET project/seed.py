"""Seed the database with demo data."""
from app import app
from models import db, User, Student, Teacher, SchoolClass, Subject, Attendance, Grade
from werkzeug.security import generate_password_hash
from datetime import date, timedelta
import random

with app.app_context():
    db.drop_all()
    db.create_all()

    # Admin user
    admin = User(username='admin', name='Administrator',
                 password_hash=generate_password_hash('admin123'))
    db.session.add(admin)

    # Classes
    classes = []
    for i in range(1, 13):
        for sec in ['A', 'B']:
            c = SchoolClass(name=f'Class {i}', section=sec)
            db.session.add(c)
            classes.append(c)
    db.session.flush()

    # Subjects for each class
    subject_names = ['Mathematics', 'English', 'Science', 'Social Studies', 'Hindi',
                     'Computer Science', 'Physical Education']
    subjects = []
    for c in classes:
        for sn in subject_names[:5]:
            s = Subject(name=sn, class_id=c.id)
            db.session.add(s)
            subjects.append(s)
    db.session.flush()

    # Students
    first_names = ['Aarav','Vivaan','Aditya','Vihaan','Arjun','Sai','Reyansh',
                   'Ayaan','Krishna','Ishaan','Ananya','Saanvi','Aanya','Aadhya',
                   'Aaradhya','Myra','Sara','Diya','Riya','Priya']
    last_names = ['Sharma','Patel','Kumar','Singh','Reddy','Gupta','Verma',
                  'Joshi','Mehta','Shah']
    students = []
    for c in classes[:6]:  # Seed for first 6 classes only
        for j in range(8):
            fn = random.choice(first_names)
            ln = random.choice(last_names)
            s = Student(
                name=f'{fn} {ln}',
                roll_number=f'{c.id:02d}{j+1:03d}',
                class_id=c.id,
                section=c.section,
                gender=random.choice(['Male','Female']),
                dob=date(2010+random.randint(0,5), random.randint(1,12), random.randint(1,28)),
                parent_name=f'Mr. {ln}',
                parent_phone=f'98{random.randint(10000000,99999999)}',
                address=f'{random.randint(1,500)}, Main Street, City'
            )
            db.session.add(s)
            students.append(s)
    db.session.flush()

    # Teachers
    teacher_data = [
        ('Rajesh Kumar','Mathematics','M.Sc Mathematics'),
        ('Priya Sharma','English','M.A English'),
        ('Sunil Verma','Science','M.Sc Physics'),
        ('Anita Joshi','Social Studies','M.A History'),
        ('Vikram Singh','Hindi','M.A Hindi'),
        ('Neha Gupta','Computer Science','M.Tech CS'),
        ('Rohit Mehta','Physical Education','B.P.Ed'),
        ('Kavita Reddy','Mathematics','M.Sc Mathematics'),
    ]
    for name, subj, qual in teacher_data:
        t = Teacher(name=name, subject=subj, qualification=qual,
                    phone=f'98{random.randint(10000000,99999999)}',
                    email=f'{name.split()[0].lower()}@school.edu',
                    join_date=date(2020+random.randint(0,4), random.randint(1,12), 1))
        db.session.add(t)

    # Attendance (last 30 days)
    today = date.today()
    for s in students:
        for d in range(30):
            day = today - timedelta(days=d)
            if day.weekday() < 5:  # Weekdays only
                status = random.choices(['Present','Absent','Late'], weights=[80,15,5])[0]
                db.session.add(Attendance(student_id=s.id, date=day, status=status))

    # Grades
    class_subjects = {}
    for subj in subjects:
        class_subjects.setdefault(subj.class_id, []).append(subj)
    for s in students:
        subs = class_subjects.get(s.class_id, [])
        for subj in subs:
            for exam in ['Mid-Term', 'Final']:
                marks = round(random.uniform(35, 98), 1)
                db.session.add(Grade(student_id=s.id, subject_id=subj.id,
                    exam_name=exam, marks_obtained=marks, max_marks=100))

    db.session.commit()
    print('Database seeded successfully!')
    print(f'  Admin: admin / admin123')
    print(f'  Students: {len(students)}')
    print(f'  Teachers: {len(teacher_data)}')
    print(f'  Classes: {len(classes)}')
