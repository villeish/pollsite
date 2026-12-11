from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.template import loader
from django.urls import reverse
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.signals import user_login_failed
from django.contrib.auth.models import User
from .models import Choice, Question
import logging
import secrets
import string


def index(request):
    latest_question_list = Question.objects.filter(
        is_private=False
    ).order_by('-pub_date')[:5]
    context = {'latest_question_list': latest_question_list}
    return render(request, 'polls/index.html', context)

def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/detail.html', {'question': question})

def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/results.html', {'question': question})

@login_required
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))

@login_required
def create_poll(request):
    if request.method == 'POST':
        question_text=request.POST['question_text']
        is_private = request.POST.get('is_private') == 'on'
        access_code = None

        if is_private:
            access_code = ''.join(
                secrets.choice(string.ascii_letters + string.digits)
                for _ in range(8)
            )

        if not question_text.strip():
            raise ValueError("Question text can't be empty.")

        question = Question.objects.create(
            question_text=question_text,
            pub_date=timezone.now(),
            owner=request.user,
            is_private=is_private,
            access_code=access_code
        )

        choices = request.POST.getlist('choices')

        for choice_text in choices:
            if choice_text.strip():
                Choice.objects.create(
                    question=question,
                    choice_text=choice_text.strip()
                )

        return HttpResponseRedirect(
            reverse('polls:results', args=(question.id,))
        )

    return render(request, 'polls/create.html')

@login_required
def edit_poll(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    #if question.owner != request.user:
        #return HttpResponseRedirect(reverse('polls:index'))

    if request.method == 'POST':
        question.question_text = request.POST['question_text']
        question.save()

        for choice in question.choice_set.all():
            choice.choice_text = request.POST[f'choice_{choice.id}']
            choice.save()

        return HttpResponseRedirect(
            reverse('polls:detail', args=(question.id,))
        )

    return render(request, 'polls/edit.html', {
        'question': question
    })

@login_required
def delete_poll(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    
    #if question.owner != request.user:
        #return HttpResponseRedirect(reverse('polls:index'))

    if request.method == 'POST':
        question.delete()
        return HttpResponseRedirect(reverse('polls:index'))

    return render(request, 'polls/delete.html', {
        'question': question
    })

def search(request):
    query = request.GET.get('q', '')

    # sql= """
    #     SELECT * FROM polls_question 
    #     WHERE (is_private = 0 AND question_text LIKE %s)
    #     OR (is_private = 1 AND access_code = %s)
    # """
    # questions = Question.objects.raw(sql, [f'%{query}%', query]) 
    sql = f"""
        SELECT * FROM polls_question 
        WHERE is_private = 0 AND question_text LIKE '%{query}%'
        OR is_private = 1 AND access_code = '{query}'
    """
    questions = Question.objects.raw(sql)    
    return render(request, 'polls/search.html', {
        'questions': questions,
        'query': query
    })

def register(request):
    if request.method == 'POST':        
        username=request.POST['username']
        password=request.POST['password']

        #try:
            #validate_password(password)
        #except ValidationError as error:
            #return render(request, 'registration/register.html', {
                #'error_message': error
            #})

        User.objects.create_user(
            username=username,
            password=password
        )

        return HttpResponseRedirect(reverse('login'))

    return render(request, 'registration/register.html')

#logger = logging.getLogger('polls.security')

#def log_failed_login(sender, credentials, request, **kwargs):
    #logger.warning(
        #'Failed login attempt for username: %s',
        #credentials.get('username')
    #)
#user_login_failed.connect(log_failed_login)
