from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory
from django.shortcuts import render, get_object_or_404, redirect
from .models import Course, Enrollment, Lesson, Question, Quiz
from .forms import ChoiceFormSet, LessonForm, CourseForm, QuizForm, QuestionForm
from django.http import HttpResponseForbidden
from django.contrib import messages

@login_required
def student_dashboard(request):
    enrollments = (
        Enrollment.objects.filter(student=request.user)
        .select_related('course')
        .prefetch_related('course__lessons')
        .order_by('-enrolled_at')
    )
    return render(
        request,
        'courses/student_dashboard.html',
        {'enrollments': enrollments}
    )


@login_required
def instructor_dashboard(request):
    return render(request, 'courses/instructor_dashboard.html')


@login_required
def admin_dashboard(request):
    return render(request, 'courses/admin_dashboard.html')


@login_required
def lesson_create(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.user != course.instructor:
        return redirect('instructor_dashboard')  # simple permission check

    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            return redirect('course_detail', course_id=course.id)
    else:
        form = LessonForm()

    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})


@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    is_instructor = request.user == course.instructor

    # For students, check if enrolled
    is_enrolled = False
    if request.user.role == 'student':
        is_enrolled = course.enrollment_set.filter(student=request.user).exists()

    lessons = course.lessons.all()

    context = {
        'course': course,
        'lessons': lessons,
        'is_instructor': is_instructor,
        'is_enrolled': is_enrolled,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
def course_list(request):
    courses = Course.objects.filter(published=True).order_by('-created_at')
    return render(request, 'courses/course_list.html', {'courses': courses})


@login_required
def enroll_in_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    # Only students can enroll
    if request.user.role != 'student':
        return redirect('course_detail', course_id=course.id)
    
    # Check if already enrolled
    enrolled = Enrollment.objects.filter(course=course, student=request.user).exists()
    if not enrolled:
        Enrollment.objects.create(course=course, student=request.user)
    
    return redirect('course_detail', course_id=course.id)

@login_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.course

    # Only allow access if user is the instructor or enrolled student
    if request.user != course.instructor:
        if not course.enrollment_set.filter(student=request.user).exists():
            return HttpResponseForbidden("You are not enrolled in this course.")

    return render(request, 'courses/lesson_detail.html', {'lesson': lesson, 'course': course})


@login_required
def instructor_courses(request):
    if request.user.role != 'instructor':
        return redirect('instructor_dashboard')  # or a 403 page

    courses = Course.objects.filter(instructor=request.user).order_by('-created_at')
    return render(request, 'courses/instructor_courses.html', {'courses': courses})



@login_required
def course_create(request):
    if request.user.role != 'instructor':
        return redirect('instructor_dashboard')

    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, 'Course created successfully.')
            return redirect('instructor_courses')
    else:
        form = CourseForm()

    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Create Course'})


@login_required
def course_edit(request, course_id):
    course = get_object_or_404(Course, id=course_id, instructor=request.user)

    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully.')
            return redirect('instructor_courses')
    else:
        form = CourseForm(instance=course)

    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Edit Course'})


@login_required
def lesson_list(request, course_id):
    course = get_object_or_404(Course, id=course_id, instructor=request.user)
    lessons = course.lessons.all()
    return render(request, 'courses/lesson_list.html', {'course': course, 'lessons': lessons})


@login_required
def lesson_create(request, course_id):
    course = get_object_or_404(Course, id=course_id, instructor=request.user)

    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            return redirect('lesson_list', course_id=course.id)
    else:
        form = LessonForm()

    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})



@login_required
def lesson_edit(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id, course__instructor=request.user)
    course = lesson.course

    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            return redirect('lesson_list', course_id=course.id)
    else:
        form = LessonForm(instance=lesson)

    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})



@login_required
def quiz_create(request, course_id):
    course = get_object_or_404(Course, id=course_id, instructor=request.user)

    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.course = course
            quiz.save()
            return redirect('quiz_edit', quiz_id=quiz.id)
    else:
        form = QuizForm()

    return render(request, 'courses/quiz_form.html', {'form': form, 'course': course, 'title': 'Create Quiz'})


@login_required
def quiz_edit(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, course__instructor=request.user)
    QuestionFormSetWithChoices = inlineformset_factory(
        Quiz, Question, form=QuestionForm, extra=1, can_delete=True
    )

    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        formset = QuestionFormSetWithChoices(request.POST, instance=quiz)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            return redirect('quiz_edit', quiz_id=quiz.id)
    else:
        form = QuizForm(instance=quiz)
        formset = QuestionFormSetWithChoices(instance=quiz)

    return render(
        request,
        'courses/quiz_form.html',
        {'form': form, 'formset': formset, 'course': quiz.course, 'title': 'Edit Quiz'}
    )

@login_required
def choice_manage(request, question_id):
    question = get_object_or_404(Question, id=question_id, quiz__course__instructor=request.user)
    quiz = question.quiz

    if request.method == 'POST':
        formset = ChoiceFormSet(request.POST, instance=question)
        if formset.is_valid():
            formset.save()
            return redirect('quiz_edit', quiz_id=quiz.id)
    else:
        formset = ChoiceFormSet(instance=question)

    return render(request, 'courses/choice_form.html', {
        'formset': formset,
        'question': question,
        'quiz': quiz,
        'title': f'Manage Choices for Question: {question.text[:50]}'
    })




