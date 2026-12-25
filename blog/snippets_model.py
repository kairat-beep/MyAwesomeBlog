from django.core.paginator import Paginator
from django.db import models
from django.utils import timezone

from modelcluster.contrib.taggit import ClusterTaggableManager
from modelcluster.fields import ParentalKey
from taggit.models import TaggedItemBase
from wagtail import blocks
from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.models import Page
from wagtail.search import index


class SnippetTag(TaggedItemBase):
    content_object = ParentalKey(
        "blog.SnippetPage", related_name="tagged_items", on_delete=models.CASCADE
    )


class SnippetIndexPage(Page):
    template = "blog/snippet_index.html"
    subpage_types = ["blog.SnippetPage"]
    max_count = 1

    def entries(self):
        return SnippetPage.objects.child_of(self).live().public().order_by("-date", "-pk")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        entries = self.entries()
        context["topics"] = (SnippetTag.objects.filter(content_object__in=entries)
                             .values_list("tag__name", flat=True).order_by("tag__name").distinct())
        tag = request.GET.get("tag")
        if tag:
            entries = entries.filter(tags__name=tag)
        context["snippets"] = Paginator(entries.prefetch_related("tags"), 3).get_page(request.GET.get("page"))
        return context

    class Meta:
        verbose_name = "Snippets Index Page" 

class SnippetPage(Page):
    template = "blog/snippet.html"
    parent_page_types = ["blog.SnippetIndexPage"]
    subpage_types = []

    date = models.DateField(default=timezone.localdate)
    language = models.CharField(max_length=60, blank=True)
    description = models.TextField(blank=True)
    tags = ClusterTaggableManager(through=SnippetTag, blank=True)
    body = StreamField([
        ("heading", blocks.CharBlock(label="Heading", icon="title")),
        ("text", blocks.RichTextBlock(
            label="Text",
            features=[
                "h2", "h3", "h4",
                "bold", "italic",
                "link", "ol", "ul",
                "blockquote", "code", "hr",
            ],
        )),
        ("code", blocks.TextBlock(
            label="Code block",
            template="blog/code.html",
        )),
    ], min_num=1)

    # Search index configuration
    search_fields = Page.search_fields + [
        index.SearchField("description"),
        index.SearchField("language"),
        index.SearchField("body"),
        index.FilterField("date"),
    ]

    content_panels = Page.content_panels + [
        FieldPanel("language"), FieldPanel("description"),
        FieldPanel("tags"), FieldPanel("body"),
        FieldPanel("date")
    ]

    class Meta:
        verbose_name = "Snippet Page" 
