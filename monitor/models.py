from django.db import models


class Snapshot(models.Model):
    hostname = models.CharField(max_length=255, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    api_key_used = models.CharField(max_length=100, null=True, blank=True)  # optional tracking

    class Meta:
        indexes = [
            models.Index(fields=['hostname', '-created_at'])
        ]

    def __str__(self):
        return f"{self.hostname} @ {self.created_at:%Y-%m-%d %H:%M:%S}"


# Process represents a single process inside a snapshot
class Process(models.Model):
    snapshot = models.ForeignKey(
        Snapshot, related_name='processes', on_delete=models.CASCADE
    )
    pid = models.IntegerField()
    ppid = models.IntegerField(null=True, blank=True)  # system PPID
    parent = models.ForeignKey(  # self relation for easy hierarchy
        'self', null=True, blank=True, related_name='children', on_delete=models.CASCADE
    )
    name = models.CharField(max_length=255)
    cpu_percent = models.FloatField(null=True, blank=True)
    memory_rss = models.BigIntegerField(null=True, blank=True)  # bytes

    def __str__(self):
        return f"{self.name} ({self.pid})"
