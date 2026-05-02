from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, date

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Admin user for authentication."""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class SchoolClass(db.Model):
    """A class/grade level with a section (e.g., Class 10-A)."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)          # e.g. "Class 10"
    section = db.Column(db.String(10), nullable=False)        # e.g. "A"
    students = db.relationship('Student', backref='school_class', lazy=True)
    subjects = db.relationship('Subject', backref='school_class', lazy=True)

    @property
    def display_name(self):
        return f"{self.name} - {self.section}"

    def __repr__(self):
        return f'<SchoolClass {self.display_name}>'


class Subject(db.Model):
    """A subject linked to a class."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('school_class.id'), nullable=False)
    grades = db.relationship('Grade', backref='subject', lazy=True)

    def __repr__(self):
        return f'<Subject {self.name}>'


class Student(db.Model):
    """A student enrolled in a class."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    roll_number = db.Column(db.String(20), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('school_class.id'), nullable=False)
    section = db.Column(db.String(10))
    gender = db.Column(db.String(10))
    dob = db.Column(db.Date)
    parent_name = db.Column(db.String(120))
    parent_phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    attendances = db.relationship('Attendance', backref='student', lazy=True)
    grades = db.relationship('Grade', backref='student', lazy=True)

    def __repr__(self):
        return f'<Student {self.name}>'


class Teacher(db.Model):
    """A teacher on staff."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(100))
    qualification = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    join_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Teacher {self.name}>'


class Attendance(db.Model):
    """Daily attendance record for a student."""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(10), nullable=False)  # Present, Absent, Late

    def __repr__(self):
        return f'<Attendance {self.student_id} {self.date} {self.status}>'


class Grade(db.Model):
    """Exam marks for a student in a subject."""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    exam_name = db.Column(db.String(100), nullable=False)   # e.g. "Mid-Term", "Final"
    marks_obtained = db.Column(db.Float, nullable=False)
    max_marks = db.Column(db.Float, nullable=False, default=100)
    date = db.Column(db.Date, default=date.today)

    @property
    def percentage(self):
        if self.max_marks == 0:
            return 0
        return round((self.marks_obtained / self.max_marks) * 100, 1)

    def __repr__(self):
        return f'<Grade {self.student_id} {self.subject_id} {self.marks_obtained}>'
