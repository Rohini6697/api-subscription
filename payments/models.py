from django.db import models

class Plan(models.Model):
    name = models.CharField(max_length=50)
    amount = models.IntegerField()  # INR
    razorpay_plan_id = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return self.name
