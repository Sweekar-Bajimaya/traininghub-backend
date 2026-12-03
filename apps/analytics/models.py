from django.db import models

from apps.common.models.base import BaseModel
from apps.training.models import Training


class TrainingViewDaily(BaseModel):
    """How many times a training's page was opened on one Nepal day: one row per training per day.
    Write it only through `services.record_view`."""

    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name="+")
    day = models.DateField()
    views = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["training", "day"], name="trainingview_one_row_per_day"
            )
        ]
