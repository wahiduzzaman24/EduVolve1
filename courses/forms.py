from django import forms
from .models import Lesson
from django.forms import inlineformset_factory
from .models import Course, Quiz, Question, Choice

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'content', 'youtube_url', 'order']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
            'youtube_url': forms.URLInput(attrs={'placeholder': 'https://youtu.be/your-video-id'}),
        }
        help_texts = {
            'youtube_url': 'Enter the YouTube video URL for this lesson.',
        }

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'published']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'description', 'published']

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['text', 'order']

ChoiceFormSet = inlineformset_factory(
    Question, Choice, fields=('text', 'is_correct'), extra=2, can_delete=True
)


class ChoiceForm(forms.ModelForm):
    class Meta:
        model = Choice
        fields = ['text', 'is_correct']

ChoiceFormSet = inlineformset_factory(
    Question, Choice, form=ChoiceForm, extra=2, can_delete=True
)




