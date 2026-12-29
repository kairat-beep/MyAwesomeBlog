from django.shortcuts import render
from wagtail.models import Site

from blog.models import PostIndexPage, PostPage
from blog.snippets_model import SnippetIndexPage


def index(request):
    site = Site.find_for_request(request)

    if not site:
        return render(request, "home.html")

    root = site.root_page

    post_index = (
        PostIndexPage.objects.live().public().child_of(root).first()
    )

    snippet_index = (
        SnippetIndexPage.objects.live().public().child_of(root).first()
    )

    posts = (
        PostPage.objects.live().public()
        .child_of(post_index)
        .order_by("-date", "-pk")[:4]
        if post_index else []
    )

    snippets = (
        snippet_index.entries().defer("body")[:4]
        if snippet_index else []
    )

    return render(request, "home.html", {
        "post_index": post_index,
        "snippet_index": snippet_index,
        "posts": posts,
        "snippets": snippets,
    })
