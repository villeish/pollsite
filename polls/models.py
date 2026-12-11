import datetime
from django.conf import settings
from django.db import models
from django.utils import timezone


class Question(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    question_text = models.CharField(max_length=200)
    pub_date = models.DateTimeField('date published')
    is_private = models.BooleanField(default=False)
    access_code = models.CharField(max_length=20, blank=True, null=True)
    def __str__(self):
        return self.question_text
    def was_published_recently(self):
        return self.pub_date >= timezone.now() - datetime.timedelta(days=1)


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choice_text = models.CharField(max_length=200)
    votes = models.IntegerField(default=0)
    def __str__(self):
        return self.choice_text