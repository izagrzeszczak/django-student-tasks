from django.shortcuts import render, get_object_or_404
from .models import Post, Category

def post_list(request):
    posts = (
        Post.objects.filter(published=True)
        .select_related("author")
        .prefetch_related("categories")
        .order_by("-created_at")
    )
    return render(request, "blog/post_list.html", {"posts": posts})

def post_detail(request, id: int):
    post = get_object_or_404(
        Post.objects.select_related("author").prefetch_related("categories"),
        id=id,
        published=True,
    )
    return render(request, "blog/post_detail.html", {"post": post})

def category_posts(request, id: int):
    category = get_object_or_404(Category, id=id)
    posts = (
        category.posts.filter(published=True)
        .select_related("author")
        .prefetch_related("categories")
        .order_by("-created_at")
    )
    return render(request, "blog/category_posts.html", {"category": category, "posts": posts})
