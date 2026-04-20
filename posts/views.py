from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Post
from .uvm_gen import generate_uvm_from_json
from .ral_generator import generate_ral_from_json

import json
import os

# Lưu thư mục output gần nhất
LAST_OUTPUT_DIR = None

def home(request):
    posts = Post.objects.all().order_by('-date_posted')
    return render(request, 'posts/base.html', {'posts': posts})


def uvmgenerator(request):
    return render(request, 'posts/fima-dut-generator.html')

def ral(request):
    return render(request, 'posts/ral_generator.html')

@csrf_exempt
def ralgenerator(request):
    global LAST_OUTPUT_DIR
    if request.method != 'POST':
        return JsonResponse({"status": "error", "message": "POST only"})

    try:
        
        data = json.loads(request.body)

        output_dir = generate_ral_from_json(data)
        LAST_OUTPUT_DIR = output_dir
        print(f"DEBUG: LAST_OUTPUT_DIR = {LAST_OUTPUT_DIR}")
        # Generate RAL

        return JsonResponse({
            "status": "ok"
        })

    except Exception as e:
        print("ERROR:", str(e))
        return JsonResponse({
            "status": "error",
            "message": str(e)
        })
    #return JsonResponse({"status": "ok", "message": "RAL generation not implemented yet"})
@csrf_exempt
def generate(request):
    global LAST_OUTPUT_DIR

    if request.method != 'POST':
        return JsonResponse({"status": "error", "message": "POST only"})

    try:
        data = json.loads(request.body)

        # Generate UVM
        output_dir = generate_uvm_from_json(data)
        LAST_OUTPUT_DIR = output_dir

        print(f"DEBUG: Generated at {output_dir}")

        return JsonResponse({
            "status": "ok"
        })

    except Exception as e:
        print("ERROR:", str(e))
        return JsonResponse({
            "status": "error",
            "message": str(e)
        })

# 🔥 NEW: build tree structure (GIỐNG VSCode)
def build_file_tree(output_dir):
    tree = {}

    for root, dirs, files in os.walk(output_dir):
        rel_path = os.path.relpath(root, output_dir)

        current = tree

        # đi vào đúng folder
        if rel_path != ".":
            parts = rel_path.split(os.sep)
            for part in parts:
                current = current.setdefault(part, {})

        # add files
        for file in files:
            file_path = os.path.join(root, file)

            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    current[file] = f.read()
            except Exception as e:
                current[file] = f"Error: {str(e)}"

    return tree


def preview(request):
    global LAST_OUTPUT_DIR

    print(f"PREVIEW - DEBUG: LAST_OUTPUT_DIR = {LAST_OUTPUT_DIR}")
     
    if not LAST_OUTPUT_DIR or not os.path.exists(LAST_OUTPUT_DIR):

        return render(request, "posts/preview.html", {
            "files": {},
            "error": "No generated files found"
        })

    # 🔥 DÙNG TREE thay vì flat files
    file_tree = build_file_tree(LAST_OUTPUT_DIR)
    return render(request, "posts/preview.html", {
        "files": file_tree
    })

import zipfile
from django.http import HttpResponse

def download_zip(request):
    global LAST_OUTPUT_DIR

    if not LAST_OUTPUT_DIR or not os.path.exists(LAST_OUTPUT_DIR):
        return HttpResponse("No files", status=404)

    response = HttpResponse(content_type='application/zip')
    response['Content-Disposition'] = 'attachment; filename="uvm_env.zip"'

    zip_file = zipfile.ZipFile(response, 'w')

    for root, dirs, files in os.walk(LAST_OUTPUT_DIR):
        for file in files:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, LAST_OUTPUT_DIR)
            zip_file.write(full_path, rel_path)

    zip_file.close()
    return response

