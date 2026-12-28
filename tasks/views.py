import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from .models import Task


@require_http_methods(["GET"])
def task_list(request):

    tasks = Task.objects.all().values(
        'id',
        'title',
        'description',
        'status',
        'created_at',
    )

    return JsonResponse(list(tasks), safe=False)


@csrf_exempt
@require_http_methods(["POST"])
def create_task(request):

    data = json.loads(request.body)

    task = Task.objects.create(
        title=data['title'],
        description=data.get('description', '')
    )

    return JsonResponse({
        'message': 'Task created successfully',
        'id': task.id,
        'title': task.title,
    }, status=201)


@csrf_exempt
@require_http_methods(["POST"])
def complete_task(request, task_id):

    task = Task.objects.get(id=task_id)

    task.status = 'completed'
    task.save()

    return JsonResponse({
        'message': 'Task completed successfully'
    })