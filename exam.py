from datetime import datetime, timedelta

class Question:
    def __init__(self, question_id, text, qtype, options=None, correct_ans=None, marks=1):
        self.question_id = question_id
        self.text = text
        self.type = qtype
        self.options = options or []
        self.correct_ans = correct_ans
        self.marks = marks

    def validate(self):
        if self.is_objective() and not self.options:
            return False
        if self.correct_ans is None:
            return False
        return True

    def get_marks(self):
        return self.marks

    def is_objective(self):
        return self.type.lower() in ("mcq", "objective")


class Exam:
    def __init__(
        self,
        exam_id,
        title,
        subject,
        duration_minutes,
        total_marks,
        question_ids,
        scheduled_start,
        scheduled_end,
    ):
        self.exam_id = exam_id
        self.title = title
        self.subject = subject
        self.duration_minutes = duration_minutes
        self.total_marks = total_marks
        self.question_ids = question_ids
        self.scheduled_start = scheduled_start
        self.scheduled_end = scheduled_end
        self.status = "draft"
        self.results_published = False

    def publish(self):
        self.status = "published"

    def start(self):
        now = datetime.now()
        if now < self.scheduled_start:
            raise ValueError("Exam not available yet")
        if now > self.scheduled_end:
            raise ValueError("Exam window has closed")
        self.status = "active"
        return True

    def end(self):
        self.status = "closed"

    def set_results(self):
        self.results_published = True


class ExamAttempt:
    def __init__(self, attempt_id, student_id, exam_id):
        self.attempt_id = attempt_id
        self.student_id = student_id
        self.exam_id = exam_id
        self.start_time = datetime.now()
        self.end_time = None
        self.answers = {}
        self.score = 0
        self.status = "started"
        self.result = None

    def submit_ans(self, question_id, answer):
        if self.status != "started":
            raise ValueError("Cannot submit answers after attempt is closed")
        self.answers[question_id] = answer

    def auto_grade(self, question_bank):
        total_score = 0
        for qid, answer in self.answers.items():
            question = question_bank.get_question(qid)
            if question and question.correct_ans == answer:
                total_score += question.get_marks()
        self.score = total_score
        return total_score

    def auto_submit(self, question_bank):
        if self.status == "submitted":
            return
        self.end_time = datetime.now()
        self.status = "submitted"
        self.auto_grade(question_bank)

    def create_result(self):
        self.result = Result(
            result_id=f"R-{self.attempt_id}",
            attempt_id=self.attempt_id,
            total_marks=self.score,
            scored=self.score,
        )
        return self.result


class QuestionBank:
    def __init__(self, bank_id):
        self.bank_id = bank_id
        self.questions = {}
        self.tags = set()

    def add_question(self, question, tags=None):
        if not question.validate():
            raise ValueError("Question validation failed")
        self.questions[question.question_id] = question
        for tag in tags or []:
            self.tags.add(tag)

    def get_question(self, question_id):
        return self.questions.get(question_id)


class Student:
    def __init__(self, student_id, name, roll_no):
        self.student_id = student_id
        self.name = name
        self.roll_no = roll_no
        self.enrolled_exams = []
        self.attempts = []

    def enroll_exam(self, exam):
        self.enrolled_exams.append(exam)

    def start_exam(self, exam, question_bank):
        if exam not in self.enrolled_exams:
            raise ValueError("Student is not enrolled for this exam")
        exam.start()
        attempt = ExamAttempt(
            attempt_id=f"A-{self.student_id}-{exam.exam_id}",
            student_id=self.student_id,
            exam_id=exam.exam_id,
        )
        
        self.attempts.append(attempt)
        return attempt

    def submit_exam(self, attempt, question_bank):
        attempt.auto_submit(question_bank)
        return attempt.create_result()

    def view_results(self):
        return [attempt.result for attempt in self.attempts if attempt.result is not None]


class Result:
    def __init__(self, result_id, attempt_id, total_marks, scored):
        self.result_id = result_id
        self.attempt_id = attempt_id
        self.total_marks = total_marks
        self.scored = scored
        self.percentage = self._compute_percentage()
        self.grade = self._compute_grade()

    def _compute_percentage(self):
        if self.total_marks == 0:
            return 0
        return round((self.scored / self.total_marks) * 100, 2)

    def _compute_grade(self):
        if self.percentage >= 90:
            return "A"
        if self.percentage >= 75:
            return "B"
        if self.percentage >= 60:
            return "C"
        if self.percentage >= 40:
            return "D"
        return "F"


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