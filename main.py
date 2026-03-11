from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, create_engine, func
from sqlalchemy.orm import relationship, declarative_base, sessionmaker, joinedload

Base = declarative_base()



class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    telegram_id = Column(String)

    submissions = relationship("Submission", back_populates="student")


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(Text)

    submissions = relationship("Submission", back_populates="assignment")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True)

    student_id = Column(Integer, ForeignKey("students.id"))
    assignment_id = Column(Integer, ForeignKey("assignments.id"))

    answer_text = Column(Text)

    is_checked = Column(Boolean, default=False)
    score = Column(Integer)
    ai_feedback = Column(Text)

    student = relationship("Student", back_populates="submissions")
    assignment = relationship("Assignment", back_populates="submissions")




engine = create_engine("sqlite:///database.db")
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()




if session.query(Student).count() == 0:

    student1 = Student(name="Ali", telegram_id="123456")
    student2 = Student(name="Vali", telegram_id="654321")

    assignment1 = Assignment(title="Python vazifa", description="1-vazifa")
    assignment2 = Assignment(title="SQL vazifa", description="2-vazifa")

    session.add_all([student1, student2, assignment1, assignment2])
    session.commit()

    sub1 = Submission(student_id=1, assignment_id=1, answer_text="Javob 1", is_checked=False)
    sub2 = Submission(student_id=1, assignment_id=2, answer_text="Javob 2", is_checked=True, score=80)
    sub3 = Submission(student_id=2, assignment_id=2, answer_text="Javob 3", is_checked=True, score=90)

    session.add_all([sub1, sub2, sub3])
    session.commit()


print("\n1. Tekshirilmagan ishlar:")

unchecked = session.query(Submission).filter(Submission.is_checked == False).all()

for u in unchecked:
    print("Submission ID:", u.id)



print("\n2. Telegram ID 123456 bo'lgan talabaning ishlari:")

student_submissions = session.query(Submission)\
    .join(Student)\
    .filter(Student.telegram_id == "123456")\
    .all()

for s in student_submissions:
    print("Submission:", s.id, "Javob:", s.answer_text)



print("\n3. Submission 5 ni yangilash:")

submission = session.query(Submission).filter(Submission.id == 5).first()

if submission:
    submission.is_checked = True
    submission.score = 85
    submission.ai_feedback = "Yaxshi bajarilgan"

    session.commit()

    print("Yangilandi")
else:
    print("ID 5 topilmadi")


print("\n4. Assignment 2 o'rtacha bahosi:")

avg_score = session.query(func.avg(Submission.score))\
    .filter(
        Submission.assignment_id == 2,
        Submission.score != None
    ).scalar()

print("O'rtacha baho:", avg_score)


print("\n5. Tekshirilgan ishlar va talabalar:")

checked = session.query(Submission)\
    .options(joinedload(Submission.student))\
    .filter(Submission.is_checked == True)\
    .all()

for c in checked:
    print(c.student.name, "-", c.score)