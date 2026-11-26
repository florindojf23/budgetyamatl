
def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)

    from courses.models import Registration
    from decimal import Decimal

    for course in self.fields['course'].queryset:
        registrations = Registration.objects.filter(
            cohort__course=course
        )

        expected = sum(
            (r.total_fee for r in registrations),
            Decimal('0.00')
        )

        collected = registrations.aggregate(
            total=__import__('django.db.models', fromlist=['Sum']).Sum('amount_paid')
        )['total'] or Decimal('0.00')

        option = self.fields['course'].widget.choices

        # Attach the course financial information to its dropdown option
        self.fields['course'].widget.attrs.setdefault('data-course-info', {})
        self.fields['course'].widget.attrs['data-course-info'][str(course.pk)] = {
            'expected': str(expected),
            'collected': str(collected),
        }
