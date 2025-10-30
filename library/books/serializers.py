from rest_framework import serializers
from .models import Book
from django.utils import timezone


class BookSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Book
        fields = "__all__"
        xtra_kwargs = {
            "url": {"view_name": "book-detail", "lookup_field": "serial_number"},
        }

    def validate(self, data):
        is_borrowed = data.get(
            "is_borrowed", getattr(self.instance, "is_borrowed", False)
        )
        borrowed_by = data.get(
            "borrowed_by", getattr(self.instance, "borrowed_by", None)
        )
        borrowed_at = data.get(
            "borrowed_at", getattr(self.instance, "borrowed_at", None)
        )

        if is_borrowed:
            if not borrowed_by:
                raise serializers.ValidationError(
                    {"borrowed_by": "This field is required when the book is borrowed."}
                )
            if not borrowed_at:
                data["borrowed_at"] = timezone.now()
        else:
            data["borrowed_by"] = None
            data["borrowed_at"] = None

        return data
