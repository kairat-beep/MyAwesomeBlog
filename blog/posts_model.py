# Wagtail
from django.core.cache import cache
from django.db import models
from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone
from modelcluster.contrib.taggit import ClusterTaggableManager
from modelcluster.fields import ParentalKey
from taggit.models import TaggedItemBase
from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page
from wagtail.search import index


class PageTag(TaggedItemBase):
    content_object = ParentalKey(
        "blog.PostPage", on_delete=models.CASCADE, related_name="tagged_items"
    )


class PostPage(Page):
    """Post Page"""

    class Meta:
        verbose_name = "Post Page"
        verbose_name_plural = "Post Pages"

    template = "post/post.html"
    parent_page_types = ["blog.PostIndexPage"]
    subpage_types = []
    
    TLTR = RichTextField(blank=True)
    body = RichTextField(blank=True)
    tags = ClusterTaggableManager(through=PageTag, blank=True)
    date = models.DateTimeField(default=timezone.now, blank=True, db_index=True)
    view_count = models.PositiveBigIntegerField(default=0)

    # Search index configuration
    search_fields = Page.search_fields + [
        index.SearchField("body"),
        index.FilterField("date"),
    ]

    content_panels = Page.content_panels + [
        FieldPanel("TLTR"),
        FieldPanel("body"),
        FieldPanel("tags"),
        FieldPanel("date"),
    ]


    def serve(self, request):
        # Increment the visit count
        PostPage.objects.filter(pk=self.pk).update(view_count=F("view_count") + 1)

        cache_key = f"page-html-{self.id}"

        cached_html = cache.get(cache_key)
        if cached_html:
            return HttpResponse(cached_html)

        response = super().serve(request)
        response.render()
        cache.set(cache_key, response.content, 60)
        return response

# Register your models here.
from django.contrib import admin

class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "view_count", "TLTR"]
    verbose_name = "Post Visit" 


admin.site.register(PostPage, PostAdmin)
