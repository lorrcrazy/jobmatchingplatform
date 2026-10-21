import csv
from django.db.models import Count
from django.http import HttpResponse
from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from .models import Recruiter, Jobseeker
from .services import change_role


class RoleAdmin(admin.ModelAdmin):
    list_display = ("user",)
    search_fields = ("user__username", "user__email")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(Recruiter, RoleAdmin)
admin.site.register(Jobseeker, RoleAdmin)

admin.site.unregister(User)


@admin.register(User)
class AccountAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "role",
        "is_active",
        "is_staff",
        "is_superuser",
    )

    actions = [
    "set_jobseeker",
    "set_recruiter",
    "set_both",
    "export_users",
    ]

    @admin.display(description="Role")
    def role(self, obj):
        if obj.is_superuser:
            return "Administrator"

        recruiter = Recruiter.objects.filter(user=obj).exists()
        jobseeker = Jobseeker.objects.filter(user=obj).exists()

        if recruiter and jobseeker:
            return "Jobseeker and Recruiter"
        if recruiter:
            return "Recruiter"
        if jobseeker:
            return "Jobseeker"
        return "Not assigned"

    def get_actions(self, request):
        actions = super().get_actions(request)

        if not request.user.is_superuser:
            for name in ("set_jobseeker", "set_recruiter", "set_both"):
                actions.pop(name, None)

        return actions

    def update_roles(self, request, queryset, role):
        if not (request.user.is_active and request.user.is_superuser):
            raise PermissionDenied

        updated = 0

        for user in queryset:
            try:
                change_role(request.user, user, role)
            except ValidationError as error:
                self.message_user(
                    request,
                    f"{user.username}: {'; '.join(error.messages)}",
                    level=messages.WARNING,
                )
            else:
                self.log_change(request, user, f"Set role to {role}.")
                updated += 1

        if updated:
            self.message_user(
                request,
                f"Updated {updated} user(s).",
                level=messages.SUCCESS,
            )

    @admin.action(description="Set role to Jobseeker")
    def set_jobseeker(self, request, queryset):
        self.update_roles(request, queryset, "jobseeker")

    @admin.action(description="Set role to Recruiter")
    def set_recruiter(self, request, queryset):
        self.update_roles(request, queryset, "recruiter")

    @admin.action(description="Set role to Jobseeker and Recruiter")
    def set_both(self, request, queryset):
        self.update_roles(request, queryset, "both")

    def has_export_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    @admin.action(
        description="Export selected users to CSV",
        permissions=["export"],
    )
    def export_users(self, request, queryset):
        if not self.has_export_permission(request):
            raise PermissionDenied

        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="users.csv"'
        response["Cache-Control"] = "no-store"
        response.write("\ufeff")

        writer = csv.writer(response)
        writer.writerow([
            "User ID",
            "Username",
            "Role",
            "Active",
            "Date Joined",
            "Last Login",
            "Job Postings",
            "Applications",
        ])

        users = queryset.annotate(
            job_count=Count("recruiter_user__jobs", distinct=True),
            application_count=Count("applications", distinct=True),
        ).order_by("pk")

        for user in users:
            username = user.username

            if username.lstrip().startswith(("=", "+", "-", "@")):
                username = "'" + username
            elif username.startswith(("\t", "\r", "\n")):
                username = "'" + username

            writer.writerow([
                user.pk,
                username,
                self.role(user),
                user.is_active,
                user.date_joined.isoformat(),
                user.last_login.isoformat() if user.last_login else "",
                user.job_count,
                user.application_count,
            ])

        return response