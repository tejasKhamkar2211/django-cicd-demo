from django.urls import path

from . import views


urlpatterns = [

    path(
        'tasks/',
        views.task_list,
        name='task-list'
    ),

    path(
        'tasks/create/',
        views.create_task,
        name='create-task'
    ),

    path(
        'tasks/<int:task_id>/complete/',
        views.complete_task,
        name='complete-task'
    ),

]
