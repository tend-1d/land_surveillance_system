from django.contrib.auth.models import User
from django.db import models


class AreaOfInterest(models.Model):
    LENS_CHOICES = [
        ('forest', 'Forest Guard'),
        ('water', 'Water Guard'),
        ('agri', 'Agri-Guard'),
    ]

    name = models.CharField(max_length=150)
    county = models.CharField(max_length=100)
    lens = models.CharField(max_length=20, choices=LENS_CHOICES, default='forest')
    description = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    threshold = models.DecimalField(max_digits=5, decimal_places=2, default=0.20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Areas of Interest'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_lens_display()})"


class AnalysisJob(models.Model):
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    aoi = models.ForeignKey(AreaOfInterest, on_delete=models.CASCADE, related_name='analysis_jobs')
    name = models.CharField(max_length=180)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='queued')
    summary = models.TextField(blank=True)
    executed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Alert(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('under_verification', 'Under Verification'),
        ('confirmed', 'Confirmed'),
        ('false_positive', 'False Positive'),
        ('closed', 'Closed'),
    ]

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    aoi = models.ForeignKey(AreaOfInterest, on_delete=models.CASCADE, related_name='alerts')
    analysis_job = models.ForeignKey(AnalysisJob, on_delete=models.SET_NULL, null=True, blank=True, related_name='alerts')
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100, help_text='e.g. Forest Disturbance, Flood, Crop Stress')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='new')
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    confidence_score = models.DecimalField(max_digits=4, decimal_places=2, default=0.80)
    affected_area_hectares = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    detection_date = models.DateField()
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class VerificationReport(models.Model):
    FIELD_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]

    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='verifications')
    ranger = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    field_status = models.CharField(max_length=20, choices=FIELD_STATUS_CHOICES, default='pending')
    ranger_notes = models.TextField()
    photo = models.ImageField(upload_to='verification_photos/', blank=True, null=True)
    verified_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-verified_at']

    def __str__(self):
        return f"Verification for {self.alert.title}"
