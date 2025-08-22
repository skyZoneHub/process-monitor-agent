from rest_framework import serializers
from .models import Snapshot, Process

# ---------- INPUT SERIALIZERS (Agent -> Backend) ----------

class ProcessInSerializer(serializers.Serializer):
    pid = serializers.IntegerField()
    ppid = serializers.IntegerField(allow_null=True, required=False)
    name = serializers.CharField()
    cpu_percent = serializers.FloatField(required=False, allow_null=True)
    memory_rss = serializers.IntegerField(required=False, allow_null=True)


class UploadPayloadSerializer(serializers.Serializer):
    hostname = serializers.CharField()
    processes = ProcessInSerializer(many=True)
    api_key = serializers.CharField(required=False, allow_blank=True)   # optional authentication key


# ---------- OUTPUT SERIALIZERS (Backend -> Frontend) ----------

class ProcessOutSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()  # for hierarchy

    class Meta:
        model = Process
        fields = (
            'pid',
            'ppid',
            'name',
            'cpu_percent',
            'memory_rss',
            'children',
        )

    def get_children(self, obj):
        """Return serialized children for tree view"""
        return ProcessOutSerializer(obj.children.all(), many=True).data


class SnapshotOutSerializer(serializers.ModelSerializer):
    processes = serializers.SerializerMethodField()

    class Meta:
        model = Snapshot
        fields = ('hostname', 'created_at', 'processes')

    def get_processes(self, obj):
        """Return only root processes (ppid == 0 or no parent)"""
        root_processes = obj.processes.filter(parent__isnull=True)
        return ProcessOutSerializer(root_processes, many=True).data
