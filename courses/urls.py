from django.urls import path
from .views import (
    choice_manage,
    student_dashboard,
    instructor_dashboard,
    admin_dashboard,
    lesson_create,
    course_detail,
    course_list,
    enroll_in_course,
    lesson_detail,
    instructor_courses,
    course_create,
    course_edit,
    lesson_list,
    lesson_edit,
    quiz_create,
    quiz_edit,
)

urlpatterns = [
    path('student/dashboard/', student_dashboard, name='student_dashboard'),
    path('instructor/dashboard/', instructor_dashboard, name='instructor_dashboard'),
    path('adminpanel/dashboard/', admin_dashboard, name='admin_dashboard'),

    path('instructor/course/<int:course_id>/lesson/add/', lesson_create, name='lesson_create'),
    path('course/<int:course_id>/', course_detail, name='course_detail'),
    path('courses/', course_list, name='course_list'),
    path('course/<int:course_id>/enroll/', enroll_in_course, name='enroll_in_course'),
    path('lesson/<int:lesson_id>/', lesson_detail, name='lesson_detail'),
    path('instructor/courses/', instructor_courses, name='instructor_courses'),
    path('instructor/course/create/', course_create, name='course_create'),
    path('instructor/course/<int:course_id>/edit/', course_edit, name='course_edit'),
    path('instructor/course/<int:course_id>/lessons/', lesson_list, name='lesson_list'),
    path('instructor/lesson/<int:lesson_id>/edit/', lesson_edit, name='lesson_edit'),
    path('instructor/course/<int:course_id>/quiz/create/', quiz_create, name='quiz_create'),
    path('instructor/quiz/<int:quiz_id>/edit/', quiz_edit, name='quiz_edit'),
    path('instructor/question/<int:question_id>/choices/', choice_manage, name='choice_manage'),


]
