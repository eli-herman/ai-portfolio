from django.contrib import admin

from .models import ContactMessage, Project, Skill


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "order")
    list_editable = ("order",)
    list_filter = ("category",)
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "order")
    list_filter = ("category",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "company", "created", "handled")
    list_editable = ("handled",)
    readonly_fields = ("name", "email", "company", "message", "created")
