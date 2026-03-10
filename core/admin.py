from django.contrib import admin

from .models import Alert, AnalysisJob, AreaOfInterest, VerificationReport


@admin.register(AreaOfInterest)
class AreaOfInterestAdmin(admin.ModelAdmin):
    list_display = ('name', 'county', 'lens', 'threshold', 'is_active', 'created_at')
    list_filter = ('lens', 'county', 'is_active')
    search_fields = ('name', 'county', 'description')


@admin.register(AnalysisJob)
class AnalysisJobAdmin(admin.ModelAdmin):
    list_display = ('name', 'aoi', 'start_date', 'end_date', 'status', 'executed_by', 'created_at')
    list_filter = ('status', 'aoi__lens', 'aoi__county')
    search_fields = ('name', 'summary', 'aoi__name')


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('title', 'aoi', 'category', 'severity', 'status', 'confidence_score', 'detection_date')
    list_filter = ('status', 'severity', 'category', 'aoi__lens', 'aoi__county')
    search_fields = ('title', 'category', 'description', 'aoi__name')


@admin.register(VerificationReport)
class VerificationReportAdmin(admin.ModelAdmin):
    list_display = ('alert', 'ranger', 'field_status', 'verified_at')
    list_filter = ('field_status', 'verified_at')
    search_fields = ('alert__title', 'ranger__username', 'ranger_notes')
