from django.shortcuts import render

# Create your views here.

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.db.models import Max
from django.utils.dateparse import parse_datetime
from .models import Snapshot, Process
from .serializers import UploadPayloadSerializer, SnapshotOutSerializer
from .permissions import HasAgentAPIKey

@api_view(['POST'])
@permission_classes([HasAgentAPIKey])
def upload(request):
    """
    Agent calls this endpoint to upload one full snapshot
    """
    ser = UploadPayloadSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    data = ser.validated_data

    with transaction.atomic():
        snap = Snapshot.objects.create(hostname=data['hostname'])
        procs = [
            Process(
                snapshot=snap,
                pid=p.get('pid'),
                ppid=p.get('ppid'),
                name=p.get('name')[:255],
                cpu_percent=p.get('cpu_percent'),
                memory_rss=p.get('memory_rss'),
            )
            for p in data['processes']
        ]
        Process.objects.bulk_create(procs, batch_size=1000)

    return Response({"status": "ok", "snapshot_id": snap.id}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
def hosts(request):
    """
    List distinct hostnames with their latest timestamp
    """
    qs = (Snapshot.objects
          .values('hostname')
          .annotate(latest=Max('created_at'))
          .order_by('hostname'))
    return Response(list(qs))

@api_view(['GET'])
def latest(request):
    """
    Get latest snapshot (optionally for a specific hostname ?hostname=XYZ)
    """
    hostname = request.GET.get('hostname')
    qs = Snapshot.objects.all()
    if hostname:
        qs = qs.filter(hostname=hostname)
    snap = qs.order_by('-created_at').first()
    if not snap:
        return Response({"detail": "No data yet"}, status=404)
    out = SnapshotOutSerializer(snap).data
    return Response(out)

def index(request):
    # simple template for the UI
    return render(request, 'index.html')
