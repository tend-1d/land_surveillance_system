from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AnalysisJobForm, VerificationReportForm
from .models import Alert, AnalysisJob, AreaOfInterest


def home(request):
    context = {
        'aoi_count': AreaOfInterest.objects.filter(is_active=True).count(),
        'alert_count': Alert.objects.count(),
        'confirmed_count': Alert.objects.filter(status='confirmed').count(),
        'recent_alerts': Alert.objects.select_related('aoi')[:5],
    }
    return render(request, 'core/home.html', context)


@login_required
def dashboard(request):
    alerts = Alert.objects.select_related('aoi')[:6]
    recent_jobs = AnalysisJob.objects.select_related('aoi', 'executed_by')[:5]
    status_summary = Alert.objects.values('status').annotate(total=Count('id')).order_by('status')
    context = {
        'alerts': alerts,
        'recent_jobs': recent_jobs,
        'aoi_total': AreaOfInterest.objects.count(),
        'alert_total': Alert.objects.count(),
        'job_total': AnalysisJob.objects.count(),
        'new_total': Alert.objects.filter(status='new').count(),
        'verified_total': Alert.objects.filter(status='confirmed').count(),
        'status_summary': status_summary,
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def aoi_list(request):
    aois = AreaOfInterest.objects.all()
    return render(request, 'core/aoi_list.html', {'aois': aois})


@login_required
def alert_list(request):
    alerts = Alert.objects.select_related('aoi', 'analysis_job').all()
    return render(request, 'core/alerts.html', {'alerts': alerts})


@login_required
def analysis_job_list(request):
    jobs = AnalysisJob.objects.select_related('aoi', 'executed_by').all()
    return render(request, 'core/analysis_jobs.html', {'jobs': jobs})


@login_required
def run_analysis(request):
    if request.method == 'POST':
        form = AnalysisJobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.executed_by = request.user
            job.status = 'completed'
            if not job.summary:
                job.summary = 'Simulated Sentinel-2 change detection run completed from the web console.'
            job.save()

            base_lat = Decimal(str(job.aoi.latitude))
            base_lon = Decimal(str(job.aoi.longitude))
            lens_defaults = {
                'forest': ('Forest Disturbance', 'high', Decimal('0.84'), Decimal('3.40')),
                'water': ('Water Level Change', 'medium', Decimal('0.78'), Decimal('2.10')),
                'agri': ('Crop Stress', 'medium', Decimal('0.74'), Decimal('4.80')),
            }
            category, severity, confidence, area = lens_defaults.get(job.aoi.lens, ('Environmental Change', 'medium', Decimal('0.70'), Decimal('1.50')))
            Alert.objects.create(
                aoi=job.aoi,
                analysis_job=job,
                title=f'{category} detected in {job.aoi.name}',
                category=category,
                severity=severity,
                confidence_score=confidence,
                affected_area_hectares=area,
                latitude=base_lat + Decimal('0.012300'),
                longitude=base_lon + Decimal('0.009700'),
                detection_date=timezone.localdate(),
                description=(
                    f'Automated monitoring run from {job.start_date} to {job.end_date} flagged a potential {category.lower()} '
                    f'event near {job.aoi.name}. This record is generated from the web UI simulation and is ready for analyst review.'
                ),
                created_by=request.user,
            )
            messages.success(request, 'Analysis job completed and a sample alert has been generated.')
            return redirect('analysis_jobs')
    else:
        form = AnalysisJobForm()

    return render(request, 'core/run_analysis.html', {'form': form})


@login_required
def alert_detail(request, pk):
    alert = get_object_or_404(Alert.objects.select_related('aoi', 'analysis_job'), pk=pk)
    reports = alert.verifications.select_related('ranger').all()

    if request.method == 'POST':
        form = VerificationReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.alert = alert
            report.ranger = request.user
            report.save()

            if report.field_status == 'verified':
                alert.status = 'confirmed'
            elif report.field_status == 'rejected':
                alert.status = 'false_positive'
            else:
                alert.status = 'under_verification'
            alert.save()
            messages.success(request, 'Verification report saved successfully.')
            return redirect('alert_detail', pk=alert.pk)
    else:
        form = VerificationReportForm()

    return render(
        request,
        'core/alert_detail.html',
        {'alert': alert, 'reports': reports, 'form': form},
    )
