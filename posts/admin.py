from django.contrib import admin
from .models import Post, IP, Signal   #
from .models import Post

admin.site.register(Post)     # Đăng ký bảng Product
admin.site.register(IP)
admin.site.register(Signal)