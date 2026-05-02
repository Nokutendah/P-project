from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Student, Teacher, SchoolClass, Subject, Attendance, Grade
from config import Config
from datetime import date, datetime

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─── AUTH ─────────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username', '').strip()).first()
        if user and check_password_hash(user.password_hash, request.form.get('password', '')):
            login_user(user)
            flash('Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('login'))


# ─── DASHBOARD ────────────────────────────────────────────────────────

@app.route('/')
@login_required
def dashboard():
    today = date.today()
    ctx = dict(
        total_students=Student.query.count(),
        total_teachers=Teacher.query.count(),
        total_classes=SchoolClass.query.count(),
        total_subjects=Subject.query.count(),
        today_present=Attendance.query.filter_by(date=today, status='Present').count(),
        today_absent=Attendance.query.filter_by(date=today, status='Absent').count(),
        today_late=Attendance.query.filter_by(date=today, status='Late').count(),
        recent_students=Student.query.order_by(Student.created_at.desc()).limit(5).all(),
        recent_teachers=Teacher.query.order_by(Teacher.created_at.desc()).limit(5).all(),
    )
    return render_template('dashboard.html', **ctx)


# ─── STUDENTS ─────────────────────────────────────────────────────────

@app.route('/students')
@login_required
def student_list():
    search = request.args.get('search', '').strip()
    cf = request.args.get('class_id', '')
    q = Student.query
    if search:
        q = q.filter(Student.name.ilike(f'%{search}%'))
    if cf:
        q = q.filter_by(class_id=int(cf))
    return render_template('students/list.html', students=q.order_by(Student.name).all(),
                           classes=SchoolClass.query.order_by(SchoolClass.name).all(),
                           search=search, class_filter=cf)


@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def student_add():
    if request.method == 'POST':
        dob_s = request.form.get('dob', '')
        s = Student(name=request.form['name'], roll_number=request.form['roll_number'],
                    class_id=int(request.form['class_id']), section=request.form.get('section',''),
                    gender=request.form.get('gender',''),
                    dob=datetime.strptime(dob_s,'%Y-%m-%d').date() if dob_s else None,
                    parent_name=request.form.get('parent_name',''),
                    parent_phone=request.form.get('parent_phone',''),
                    address=request.form.get('address',''))
        db.session.add(s)
        db.session.commit()
        flash('Student added!', 'success')
        return redirect(url_for('student_list'))
    return render_template('students/form.html', student=None,
                           classes=SchoolClass.query.order_by(SchoolClass.name).all())


@app.route('/students/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def student_edit(id):
    s = Student.query.get_or_404(id)
    if request.method == 'POST':
        dob_s = request.form.get('dob','')
        s.name = request.form['name']; s.roll_number = request.form['roll_number']
        s.class_id = int(request.form['class_id']); s.section = request.form.get('section','')
        s.gender = request.form.get('gender','')
        s.dob = datetime.strptime(dob_s,'%Y-%m-%d').date() if dob_s else None
        s.parent_name = request.form.get('parent_name','')
        s.parent_phone = request.form.get('parent_phone','')
        s.address = request.form.get('address','')
        db.session.commit()
        flash('Student updated!', 'success')
        return redirect(url_for('student_profile', id=s.id))
    return render_template('students/form.html', student=s,
                           classes=SchoolClass.query.order_by(SchoolClass.name).all())


@app.route('/students/<int:id>/delete', methods=['POST'])
@login_required
def student_delete(id):
    s = Student.query.get_or_404(id)
    Attendance.query.filter_by(student_id=id).delete()
    Grade.query.filter_by(student_id=id).delete()
    db.session.delete(s); db.session.commit()
    flash('Student deleted.', 'info')
    return redirect(url_for('student_list'))


@app.route('/students/<int:id>')
@login_required
def student_profile(id):
    s = Student.query.get_or_404(id)
    total_att = Attendance.query.filter_by(student_id=id).count()
    present = Attendance.query.filter_by(student_id=id, status='Present').count()
    att_pct = round(present/total_att*100,1) if total_att else 0
    grades = Grade.query.filter_by(student_id=id).order_by(Grade.date.desc()).all()
    return render_template('students/profile.html', student=s,
                           att_pct=att_pct, total_att=total_att, present=present, grades=grades)


# ─── TEACHERS ─────────────────────────────────────────────────────────

@app.route('/teachers')
@login_required
def teacher_list():
    search = request.args.get('search','').strip()
    q = Teacher.query
    if search:
        q = q.filter(Teacher.name.ilike(f'%{search}%'))
    return render_template('teachers/list.html', teachers=q.order_by(Teacher.name).all(), search=search)


@app.route('/teachers/add', methods=['GET','POST'])
@login_required
def teacher_add():
    if request.method == 'POST':
        jd = request.form.get('join_date','')
        t = Teacher(name=request.form['name'], subject=request.form.get('subject',''),
                    qualification=request.form.get('qualification',''),
                    phone=request.form.get('phone',''), email=request.form.get('email',''),
                    join_date=datetime.strptime(jd,'%Y-%m-%d').date() if jd else None)
        db.session.add(t); db.session.commit()
        flash('Teacher added!','success')
        return redirect(url_for('teacher_list'))
    return render_template('teachers/form.html', teacher=None)


@app.route('/teachers/<int:id>/edit', methods=['GET','POST'])
@login_required
def teacher_edit(id):
    t = Teacher.query.get_or_404(id)
    if request.method == 'POST':
        jd = request.form.get('join_date','')
        t.name=request.form['name']; t.subject=request.form.get('subject','')
        t.qualification=request.form.get('qualification','')
        t.phone=request.form.get('phone',''); t.email=request.form.get('email','')
        t.join_date=datetime.strptime(jd,'%Y-%m-%d').date() if jd else None
        db.session.commit()
        flash('Teacher updated!','success')
        return redirect(url_for('teacher_list'))
    return render_template('teachers/form.html', teacher=t)


@app.route('/teachers/<int:id>/delete', methods=['POST'])
@login_required
def teacher_delete(id):
    t = Teacher.query.get_or_404(id)
    db.session.delete(t); db.session.commit()
    flash('Teacher deleted.','info')
    return redirect(url_for('teacher_list'))


# ─── CLASSES & SUBJECTS ──────────────────────────────────────────────

@app.route('/classes')
@login_required
def class_list():
    return render_template('classes/list.html',
                           classes=SchoolClass.query.order_by(SchoolClass.name, SchoolClass.section).all())


@app.route('/classes/add', methods=['GET','POST'])
@login_required
def class_add():
    if request.method == 'POST':
        sc = SchoolClass(name=request.form['name'], section=request.form.get('section','A'))
        db.session.add(sc); db.session.commit()
        flash('Class added!','success')
        return redirect(url_for('class_list'))
    return render_template('classes/form.html', school_class=None)


@app.route('/classes/<int:id>/edit', methods=['GET','POST'])
@login_required
def class_edit(id):
    sc = SchoolClass.query.get_or_404(id)
    if request.method == 'POST':
        sc.name=request.form['name']; sc.section=request.form.get('section','A')
        db.session.commit()
        flash('Class updated!','success')
        return redirect(url_for('class_list'))
    return render_template('classes/form.html', school_class=sc)


@app.route('/classes/<int:id>/delete', methods=['POST'])
@login_required
def class_delete(id):
    sc = SchoolClass.query.get_or_404(id)
    Subject.query.filter_by(class_id=id).delete()
    for s in Student.query.filter_by(class_id=id).all():
        Attendance.query.filter_by(student_id=s.id).delete()
        Grade.query.filter_by(student_id=s.id).delete()
    Student.query.filter_by(class_id=id).delete()
    db.session.delete(sc); db.session.commit()
    flash('Class deleted.','info')
    return redirect(url_for('class_list'))


@app.route('/subjects/add', methods=['POST'])
@login_required
def subject_add():
    subj = Subject(name=request.form['name'], class_id=int(request.form['class_id']))
    db.session.add(subj); db.session.commit()
    flash('Subject added!','success')
    return redirect(url_for('class_list'))


@app.route('/subjects/<int:id>/delete', methods=['POST'])
@login_required
def subject_delete(id):
    subj = Subject.query.get_or_404(id)
    Grade.query.filter_by(subject_id=id).delete()
    db.session.delete(subj); db.session.commit()
    flash('Subject deleted.','info')
    return redirect(url_for('class_list'))


# ─── ATTENDANCE ───────────────────────────────────────────────────────

@app.route('/attendance', methods=['GET','POST'])
@login_required
def attendance_mark():
    classes = SchoolClass.query.order_by(SchoolClass.name).all()
    sc = request.args.get('class_id','')
    ad = request.args.get('date', date.today().isoformat())
    students = []; existing = {}
    if sc:
        students = Student.query.filter_by(class_id=int(sc)).order_by(Student.roll_number).all()
        recs = Attendance.query.filter_by(date=datetime.strptime(ad,'%Y-%m-%d').date())\
            .filter(Attendance.student_id.in_([s.id for s in students])).all()
        existing = {r.student_id: r.status for r in recs}
    if request.method == 'POST':
        ad_obj = datetime.strptime(request.form['date'],'%Y-%m-%d').date()
        cid = int(request.form['class_id'])
        stu = Student.query.filter_by(class_id=cid).all()
        for s in stu:
            Attendance.query.filter_by(student_id=s.id, date=ad_obj).delete()
            db.session.add(Attendance(student_id=s.id, date=ad_obj,
                                      status=request.form.get(f'status_{s.id}','Absent')))
        db.session.commit()
        flash('Attendance saved!','success')
        return redirect(url_for('attendance_mark', class_id=cid, date=ad_obj.isoformat()))
    return render_template('attendance/mark.html', classes=classes, students=students,
                           selected_class=sc, att_date=ad, existing=existing)


@app.route('/attendance/view')
@login_required
def attendance_view():
    classes = SchoolClass.query.order_by(SchoolClass.name).all()
    sc = request.args.get('class_id','')
    month = request.args.get('month', date.today().strftime('%Y-%m'))
    students = []; summary = {}
    if sc:
        students = Student.query.filter_by(class_id=int(sc)).order_by(Student.roll_number).all()
        y, m = map(int, month.split('-'))
        recs = Attendance.query.filter(Attendance.student_id.in_([s.id for s in students]),
            db.extract('year',Attendance.date)==y, db.extract('month',Attendance.date)==m).all()
        for s in students:
            sr = [r for r in recs if r.student_id==s.id]
            t=len(sr); p=sum(1 for r in sr if r.status=='Present')
            summary[s.id] = dict(total=t, present=p,
                absent=sum(1 for r in sr if r.status=='Absent'),
                late=sum(1 for r in sr if r.status=='Late'),
                percentage=round(p/t*100,1) if t else 0)
    return render_template('attendance/view.html', classes=classes, students=students,
                           selected_class=sc, month=month, summary=summary)


# ─── GRADES ───────────────────────────────────────────────────────────

@app.route('/grades', methods=['GET','POST'])
@login_required
def grade_entry():
    classes = SchoolClass.query.order_by(SchoolClass.name).all()
    sc = request.args.get('class_id','')
    ss = request.args.get('subject_id','')
    en = request.args.get('exam_name','')
    students=[]; subjects=[]; existing={}
    if sc:
        students = Student.query.filter_by(class_id=int(sc)).order_by(Student.roll_number).all()
        subjects = Subject.query.filter_by(class_id=int(sc)).all()
    if ss and en:
        recs = Grade.query.filter_by(subject_id=int(ss), exam_name=en)\
            .filter(Grade.student_id.in_([s.id for s in students])).all()
        existing = {r.student_id: r for r in recs}
    if request.method == 'POST':
        cid=int(request.form['class_id']); sid=int(request.form['subject_id'])
        exam=request.form['exam_name']; mx=float(request.form.get('max_marks',100))
        for s in Student.query.filter_by(class_id=cid).all():
            ms = request.form.get(f'marks_{s.id}','').strip()
            if ms:
                eg = Grade.query.filter_by(student_id=s.id, subject_id=sid, exam_name=exam).first()
                if eg:
                    eg.marks_obtained=float(ms); eg.max_marks=mx
                else:
                    db.session.add(Grade(student_id=s.id, subject_id=sid,
                        exam_name=exam, marks_obtained=float(ms), max_marks=mx))
        db.session.commit()
        flash('Grades saved!','success')
        return redirect(url_for('grade_entry', class_id=cid, subject_id=sid, exam_name=exam))
    return render_template('grades/entry.html', classes=classes, students=students,
        subjects=subjects, selected_class=sc, selected_subject=ss, exam_name=en, existing=existing)


@app.route('/grades/report/<int:student_id>')
@login_required
def grade_report(student_id):
    s = Student.query.get_or_404(student_id)
    grades = Grade.query.filter_by(student_id=student_id).order_by(Grade.exam_name).all()
    exams = {}
    for g in grades:
        exams.setdefault(g.exam_name, []).append(g)
    return render_template('grades/report.html', student=s, exams=exams)


# ─── INIT ─────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
