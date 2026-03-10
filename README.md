# Land Surveillance Django Starter

This starter includes:
- Bootstrap styled pages
- Django admin
- AOI management
- Analysis job console
- Alert tracking
- Field verification workflow

## Quick start

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py loaddata core/fixtures/sample_data.json
python manage.py runserver
```

## URLs
- `/` Home
- `/login/` Login
- `/dashboard/` Dashboard
- `/aois/` AOIs
- `/analysis-jobs/` Analysis jobs
- `/analysis-jobs/run/` Run sample analysis
- `/alerts/` Alerts
- `/admin/` Django admin

## Notes
The analysis screen currently simulates a Sentinel-2 run and generates a sample alert. This is the correct placeholder before wiring in Google Earth Engine or other geospatial processing.
