from sqlalchemy import Column, ForeignKey, Integer, String, Table, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

engine = create_engine("sqlite:///school.db", echo=False)


class Base(DeclarativeBase):
    pass


# association table for the many-to-many (Course <-> Student)
student_courses = Table(
    "student_courses",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id"), primary_key=True),
)


# one department -> many teachers
class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    teachers: Mapped[list["Teacher"]] = relationship(back_populates="department")

    def __repr__(self):
        return f"Department(name='{self.name}')"


# one teacher -> many courses (and each teacher belongs to one department)
class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))

    department: Mapped["Department"] = relationship(back_populates="teachers")
    courses: Mapped[list["Course"]] = relationship(back_populates="teacher")

    def __repr__(self):
        return f"Teacher(name='{self.name}')"


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))

    teacher: Mapped["Teacher"] = relationship(back_populates="courses")
    students: Mapped[list["Student"]] = relationship(
        secondary=student_courses, back_populates="courses"
    )

    def __repr__(self):
        return f"Course(title='{self.title}')"


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    courses: Mapped[list["Course"]] = relationship(
        secondary=student_courses, back_populates="students"
    )

    def __repr__(self):
        return f"Student(name='{self.name}')"


# start fresh every run
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


# seed data: 2 departments, 4 teachers, 5 courses, 6 students
with Session(engine) as session:
    science = Department(name="Science")
    humanities = Department(name="Humanities")

    garcia = Teacher(name="Ms. Garcia", department=science)
    patel = Teacher(name="Mr. Patel", department=science)
    brooks = Teacher(name="Mrs. Brooks", department=humanities)
    nguyen = Teacher(name="Mr. Nguyen", department=humanities)

    biology = Course(title="Biology", teacher=garcia)
    chemistry = Course(title="Chemistry", teacher=garcia)
    physics = Course(title="Physics", teacher=patel)
    history = Course(title="World History", teacher=brooks)
    english = Course(title="English Lit", teacher=nguyen)

    ana = Student(name="Ana")
    ben = Student(name="Ben")
    carlos = Student(name="Carlos")
    dana = Student(name="Dana")
    eli = Student(name="Eli")
    fatima = Student(name="Fatima")

    # enroll students (many-to-many) - just append to the list
    ana.courses.extend([biology, history, english])
    ben.courses.extend([biology, physics])
    carlos.courses.extend([biology, chemistry, history])
    dana.courses.extend([biology, english])
    eli.courses.extend([chemistry, physics, history])
    fatima.courses.extend([history, english])

    session.add_all([science, humanities, ana, ben, carlos, dana, eli, fatima])
    session.commit()


# demo queries
with Session(engine) as session:
    print("=== Departments and Their Teachers ===")
    for dept in session.query(Department).order_by(Department.id).all():
        names = [t.name for t in dept.teachers]
        print(f"  {dept.name}: {', '.join(names)}")

    print("\n=== Teachers and Their Courses ===")
    for teacher in session.query(Teacher).order_by(Teacher.id).all():
        titles = [c.title for c in teacher.courses]
        print(f"  {teacher.name} ({teacher.department.name}): {', '.join(titles)}")

    print("\n=== Courses and Enrolled Students ===")
    for course in session.query(Course).order_by(Course.title).all():
        names = [s.name for s in course.students]
        print(f"  {course.title} - {course.teacher.name} ({len(names)} students): {', '.join(names)}")

    print("\n=== Students and Their Courses ===")
    for student in session.query(Student).order_by(Student.name).all():
        titles = [c.title for c in student.courses]
        print(f"  {student.name}: {', '.join(titles)}")

    print("\n=== Courses With More Than 3 Students ===")
    for course in session.query(Course).order_by(Course.title).all():
        if len(course.students) > 3:
            print(f"  {course.title}: {len(course.students)} students")
