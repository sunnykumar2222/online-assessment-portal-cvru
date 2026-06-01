from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from .models import *
from django.contrib.auth.models import Group
from student.models import *
from django.utils import timezone
from student.models import StuExam_DB,StuResults_DB
from questions.questionpaper_models import QPForm
from questions.question_models import QForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import EmailMessage
from student.views import EmailThread
import random

def has_group(user, group_name):
    group = Group.objects.get(name=group_name)
    return True if group in user.groups.all() else False

@login_required(login_url='faculty-login')
def view_exams_prof(request):
    prof = request.user
    prof_user = User.objects.get(username=prof)
    permissions = False
    if prof:
        permissions = has_group(prof,"Professor")
    if permissions:
        new_Form = ExamForm(prof_user)
        if request.method == 'POST' and permissions:
            form = ExamForm(prof_user,request.POST)
            if form.is_valid():
                exam = form.save(commit=False)
                exam.professor = prof
                exam.save()
                form.save_m2m()
                return redirect('view_exams')

        exams = Exam_Model.objects.filter(professor=prof)
        return render(request, 'exam/mainexam.html', {
            'exams': exams, 'examform': new_Form, 'prof': prof,
        })
    else:
        return redirect('view_exams_student')

@login_required(login_url='faculty-login')
def add_question_paper(request):
    prof = request.user
    prof_user = User.objects.get(username=prof)
    permissions = False
    if prof:
        permissions = has_group(prof,"Professor")
    if permissions:
        new_Form = QPForm(prof_user)
        if request.method == 'POST' and permissions:
            form = QPForm(prof_user,request.POST)
            if form.is_valid():
                exam = form.save(commit=False)
                exam.professor = prof_user
                exam.save()
                form.save_m2m()
                return redirect('faculty-add_question_paper')

        exams = Exam_Model.objects.filter(professor=prof)
        # Refresh form so latest questions show in descending order (newest first)
        new_Form = QPForm(prof_user)
        new_Form.fields['questions'].queryset = new_Form.fields['questions'].queryset.order_by('-qno')
        return render(request, 'exam/addquestionpaper.html', {
            'exams': exams, 'examform': new_Form, 'prof': prof,
        })
    else:
        return redirect('view_exams_student')

@login_required(login_url='faculty-login')
def add_questions(request):
    prof = request.user
    prof_user = User.objects.get(username=prof)
    permissions = False
    if prof:
        permissions = has_group(prof,"Professor")
    if permissions:
        new_Form = QForm()
        if request.method == 'POST' and permissions:
            form = QForm(request.POST)
            if form.is_valid():
                exam = form.save(commit=False)
                exam.professor = prof_user
                exam.save()
                form.save_m2m()
                return redirect('faculty-addquestions')

        exams = Exam_Model.objects.filter(professor=prof)
        return render(request, 'exam/addquestions.html', {
            'exams': exams, 'examform': new_Form, 'prof': prof,
        })
    else:
        return redirect('view_exams_student')

@login_required(login_url='faculty-login')
def view_previousexams_prof(request):
    prof = request.user
    student = 0
    exams = Exam_Model.objects.filter(professor=prof)
    return render(request, 'exam/previousexam.html', {
        'exams': exams,'prof': prof
    })

@login_required(login_url='login')
def student_view_previous(request):
    exams = Exam_Model.objects.all()
    list_of_completed = []
    list_un = []
    for exam in exams:
        if StuExam_DB.objects.filter(examname=exam.name ,student=request.user).exists():
            if StuExam_DB.objects.get(examname=exam.name,student=request.user).completed == 1:
                list_of_completed.append(exam)
        else:
            list_un.append(exam)

    return render(request,'exam/previousstudent.html',{
        'exams':list_un,
        'completed':list_of_completed
    })

@login_required(login_url='faculty-login')
def view_students_prof(request):
    students = User.objects.filter(groups__name = "Student")
    student_name = []
    student_completed = []
    count = 0
    dicts = {}
    examn = Exam_Model.objects.filter(professor=request.user)
    for student in students:
        student_name.append(student.username)
        count = 0
        for exam in examn:
            if StuExam_DB.objects.filter(student=student,examname=exam.name,completed=1).exists():
                count += 1
            else:
                count += 0
        student_completed.append(count)
    i = 0
    for x in student_name:
        dicts[x] = student_completed[i]
        i+=1
    return render(request, 'exam/viewstudents.html', {
        'students':dicts
    })

@login_required(login_url='faculty-login')
def view_results_prof(request):
    if not has_group(request.user, "Professor"):
        return redirect('view_exams_student')

    professor_user = User.objects.get(id=request.user.id)
    prof_exams = Exam_Model.objects.filter(professor=professor_user)
    exam_names = [exam.name for exam in prof_exams]
    

    expired_exams = prof_exams.filter(end_time__lt=timezone.now())
    expired_names = [e.name for e in expired_exams]
    
    abandoned_attempts = StuExam_DB.objects.filter(examname__in=expired_names, completed=0)
    
    for attempt in abandoned_attempts:
        attempt.completed = 1 
        attempt.save()
        results = StuResults_DB.objects.get_or_create(student=attempt.student)[0]
        results.exams.add(attempt)
        results.save()

    completed_attempts = StuExam_DB.objects.filter(examname__in=exam_names, completed=1)
 
    
    results_list = []
    for attempt in completed_attempts:
        matching_exam = prof_exams.filter(name=attempt.examname).first()
        subject = matching_exam.subject if matching_exam else "General"
        semester = matching_exam.semester if matching_exam else "1"
        total_marks = matching_exam.total_marks if matching_exam else "N/A"
        
        student_info = StudentInfo.objects.filter(user=attempt.student).first()
        roll_no = student_info.roll_number if student_info and student_info.roll_number else "N/A"
        mobile_no = student_info.mobile_number if student_info and student_info.mobile_number else "N/A"

        results_list.append({
            'roll_number': roll_no,
            'mobile_number': mobile_no, 
            'student_name': attempt.student.username,
            'exam_name': attempt.examname,
            'paper_title': attempt.qpaper.qPaperTitle if attempt.qpaper else "N/A",
            'subject': subject,
            'semester': semester,
            'score': attempt.score,
            'total_marks': total_marks,
        })
        
    return render(request, 'exam/resultsstudent.html', {
        'results': results_list
    })

@login_required(login_url='login')
def view_exams_student(request):
    exams = Exam_Model.objects.all()
    list_of_completed = []
    list_un = []
    
    for exam in exams:
        if StuExam_DB.objects.filter(examname=exam.name ,student=request.user).exists():
            if StuExam_DB.objects.get(examname=exam.name,student=request.user).completed == 1:
                list_of_completed.append(exam)
        else:
            list_un.append(exam)

    return render(request,'exam/mainexamstudent.html',{
        'exams': list_un,
        'completed': list_of_completed,
        'now': timezone.now()
    })


@login_required(login_url='login')
def view_students_attendance(request):
    exams = Exam_Model.objects.all()
    list_of_completed = []
    list_un = []
    for exam in exams:
        if StuExam_DB.objects.filter(examname=exam.name ,student=request.user).exists():
            if StuExam_DB.objects.get(examname=exam.name,student=request.user).completed == 1:
                list_of_completed.append(exam)
        else:
            list_un.append(exam)

    return render(request,'exam/attendance.html',{
        'exams':list_un,
        'completed':list_of_completed
    })

def convert(seconds): 
    min, sec = divmod(seconds, 60) 
    hour, min = divmod(min, 60) 
    min += hour*60
    return "%02d:%02d" % (min, sec) 


@login_required(login_url='login')
def appear_exam(request,id):
    student = request.user
    
    examMain = Exam_Model.objects.get(pk=id)
    now = timezone.now()
    
    if now < examMain.start_time:
        messages.error(request, f"Hold on! This exam hasn't started yet. It begins at {examMain.start_time.strftime('%b %d, %I:%M %p')}.")
        return redirect('view_exams_student')
        
    if now > examMain.end_time:
        messages.error(request, "Sorry, the time window for this exam has already closed.")
        return redirect('view_exams_student')

    if request.method == 'GET':
        exam = examMain
        time_delta = exam.end_time - timezone.now()
        time = convert(time_delta.seconds)
        time = time.split(":")
        mins = time[0]
        secs = time[1]
        
        StuExam_DB.objects.get_or_create(
            examname=examMain.name, 
            student=request.user, 
            qpaper=examMain.question_paper, 
            defaults={'completed': 0, 'score': 0}
        )

        original_questions = exam.question_paper.questions.all()
        shuffled_questions = list(original_questions)
        random.shuffle(shuffled_questions)
        
        context = {
            "exam":exam,
            "question_list": shuffled_questions,
            "secs":secs,
            "mins":mins
        }
        return render(request,'exam/giveExam.html',context)
        
    if request.method == 'POST' :
        student = User.objects.get(username=request.user.username)
        paper = request.POST['paper']
        
        stuExam, created = StuExam_DB.objects.get_or_create(
            examname=paper, 
            student=student, 
            qpaper=examMain.question_paper,
            defaults={'completed': 0, 'score': 0}
        )
        if not created and stuExam.completed == 1:
            # Already submitted, don't re-grade
            return redirect('view_exams_student')
        
        qPaper = examMain.question_paper
        stuExam.qpaper = qPaper
         
        qPaperQuestionsList = examMain.question_paper.questions.all()
        for ques in qPaperQuestionsList:
            student_question = Stu_Question(student=student,question=ques.question, optionA=ques.optionA, optionB=ques.optionB,optionC=ques.optionC, optionD=ques.optionD,
            answer=ques.answer)
            student_question.save()
            stuExam.questions.add(student_question)
            stuExam.save()

        stuExam.completed = 1
        stuExam.save()
        examQuestionsList = StuExam_DB.objects.filter(student=request.user,examname=paper,qpaper=examMain.question_paper,questions__student = request.user)[0]
        
        examScore = 0
        list_i = examMain.question_paper.questions.all()
        queslist = examQuestionsList.questions.all()
        i = 0
        
        for j in range(list_i.count()):
            ques = queslist[j]
            max_m = list_i[i].max_marks
            
            # --- THE MAGIC FIX: Safely retrieve the answer ---
            ans = request.POST.get(ques.question, False)
            
            if not ans:
                ans = "E" 
                
            ques.choice = ans
            ques.save()
            
            # --- THE BULLETPROOF GRADING LOGIC ---
            correct_ans = str(ques.answer).strip().lower()
            student_ans = str(ans).strip().lower()
            
            is_correct = False
            
            if student_ans == correct_ans:
                is_correct = True
            if not is_correct:
                if correct_ans == 'a' and student_ans == str(ques.optionA).strip().lower(): is_correct = True
                elif correct_ans == 'b' and student_ans == str(ques.optionB).strip().lower(): is_correct = True
                elif correct_ans == 'c' and student_ans == str(ques.optionC).strip().lower(): is_correct = True
                elif correct_ans == 'd' and student_ans == str(ques.optionD).strip().lower(): is_correct = True
            if not is_correct:
                if student_ans == 'a' and correct_ans == str(ques.optionA).strip().lower(): is_correct = True
                elif student_ans == 'b' and correct_ans == str(ques.optionB).strip().lower(): is_correct = True
                elif student_ans == 'c' and correct_ans == str(ques.optionC).strip().lower(): is_correct = True
                elif student_ans == 'd' and correct_ans == str(ques.optionD).strip().lower(): is_correct = True


            if is_correct:
                examScore = examScore + max_m
            i+=1

        stuExam.score = examScore
        stuExam.save()
        stu = StuExam_DB.objects.filter(student=request.user,examname=examMain.name)  
        results = StuResults_DB.objects.get_or_create(student=request.user)[0]
        results.exams.add(stu[0])
        results.save()

        try:
            student_info = StudentInfo.objects.get(user=request.user)
            if student_info.parent_email:
                mail_subject = f"Exam Result: {examMain.name}"
                message = f"Dear Parent,\n\nYour child, {request.user.username}, has just completed an online exam.\n\n"
                message += f"Paper Title: {examMain.question_paper.qPaperTitle}\n"
                message += f"Score Obtained: {examScore} out of {examMain.total_marks}\n\n"
                message += "Regards,\nThe Exam Portal Team"
                
                email_obj = EmailMessage(
                    mail_subject, 
                    message, 
                    to=[student_info.parent_email]
                )
                EmailThread(email_obj).start()
        except Exception as e:
            print(f"Email sending failed: {e}")

        return redirect('view_exams_student')

@login_required(login_url='login')
def result(request,id):
    student = request.user
    exam = Exam_Model.objects.get(pk=id)
    score = StuExam_DB.objects.get(student=student,examname=exam.name,qpaper=exam.question_paper).score
    return render(request,'exam/result.html',{'exam':exam,"score":score})


def leaderboard(request):
    semester = request.GET.get('semester', 1)
    
    exams_in_sem = Exam_Model.objects.filter(semester=semester)
    exam_names = [exam.name for exam in exams_in_sem]
    
    attempts = StuExam_DB.objects.filter(examname__in=exam_names, completed=1)
    
    student_data = {}
    
    for attempt in attempts:
        user = attempt.student
        username = user.username
        
        if username not in student_data:
            info = StudentInfo.objects.filter(user=user).first()
            roll = info.roll_number if info and info.roll_number else "N/A"
            stream = info.stream if info and info.stream else "General"
            address = info.address if info and info.address else "N/A"
            
            student_data[username] = {
                'name': username,
                'roll_number': roll,
                'stream': stream,
                'address': address,
                'total_score': 0,
                'total_max': 0,
            }
        
        matching_exam = exams_in_sem.filter(name=attempt.examname).first()
        if matching_exam:
            student_data[username]['total_score'] += attempt.score
            student_data[username]['total_max'] += matching_exam.total_marks
            
    leaderboard_list = []
    for data in student_data.values():
        if data['total_max'] > 0:
            percentage = round((data['total_score'] / data['total_max']) * 100, 2)
            data['percentage'] = percentage
            leaderboard_list.append(data)
            
    leaderboard_list = sorted(leaderboard_list, key=lambda x: x['percentage'], reverse=True)
    
    top_3 = leaderboard_list[:3]
    others = leaderboard_list[3:]
    
    return render(request, 'exam/leaderboard.html', {
        'top_3': top_3,
        'others': others,
        'current_semester': int(semester),
        'all_semesters': range(1, 9)
    })