from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Post(models.Model):
    title = models.CharField(max_length=200, verbose_name="Tiêu đề")
    content = models.TextField(verbose_name="Nội dung")
    date_posted = models.DateTimeField(default=timezone.now, verbose_name="Ngày đăng")
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name="Tác giả"
    )

    class Meta:
        ordering = ['-date_posted']   # Bài mới nhất lên trên

    def __str__(self):
        return self.title
    
class IP(models.Model):
    ip_name = models.CharField(max_length=255, verbose_name="Tên IP")
    description = models.TextField(blank=True, null=True, verbose_name="Mô tả")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")

    def __str__(self):
        return self.ip_name

    class Meta:
        verbose_name = "IP Core"
        verbose_name_plural = "IP Cores"
        ordering = ['-created_at']


# ====================== BẢNG SIGNAL ======================
class Signal(models.Model):
    SIGNAL_TYPE_CHOICES = [
        ('input', 'Input'),
        ('output', 'Output'),
        ('internal', 'Internal'),
    ]

    signal_name = models.CharField(max_length=255, verbose_name="Tên Signal")
    signal_type = models.CharField(
        max_length=50, 
        choices=SIGNAL_TYPE_CHOICES,
        default='input',
        verbose_name="Loại Signal"
    )
    width = models.PositiveIntegerField(default=1, verbose_name="Độ rộng (bit)")
    
    # Foreign Key liên kết với bảng IP (ON DELETE CASCADE)
    ip = models.ForeignKey(
        IP, 
        on_delete=models.CASCADE, 
        related_name='signals',
        verbose_name="Thuộc IP"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")

    def __str__(self):
        return f"{self.signal_name} ({self.signal_type}, {self.width} bit)"

    class Meta:
        verbose_name = "Signal"
        verbose_name_plural = "Signals"
        ordering = ['ip', 'signal_name']