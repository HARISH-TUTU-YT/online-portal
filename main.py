from exam import Student
from datetime import datetime, timedelta
from exam import Question, Exam, QuestionBank, Student
if __name__ == "__main__":
    bank = QuestionBank(bank_id="QB-1")
    q1 = Question(
        question_id="Q1",
        text="What is 2 + 2?",
        qtype="mcq",
        options=["1", "2", "3", "4"],
        correct_ans="4",
        marks=2,
    )
    q2 = Question(
        question_id="Q2",
        text="What is the capital of France?",
        qtype="mcq",
        options=["Paris", "Rome", "Berlin", "Madrid"],
        correct_ans="Paris",
        marks=3,
    )
    bank.add_question(q1, tags=["math"])
    bank.add_question(q2, tags=["geography"])

    exam = Exam(
        exam_id="E-100",
        title="Basic Knowledge Test",
        subject="General",
        duration_minutes=30,
        total_marks=5,
        question_ids=["Q1", "Q2"],
        scheduled_start=datetime.now() - timedelta(minutes=1),
        scheduled_end=datetime.now() + timedelta(hours=1),
    )
    exam.publish()

    student = Student(student_id="S-1", name="Harish", roll_no="R-101")
    student.enroll_exam(exam)

    attempt = student.start_exam(exam, bank)
    attempt.submit_ans("Q1", "4")
    attempt.submit_ans("Q2", "Paris")
    result = student.submit_exam(attempt, bank)

    print("Result:", result.result_id, "Score:", result.scored, "Grade:", result.grade)