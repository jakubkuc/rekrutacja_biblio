from rest_framework import generics, status
from rest_framework.response import Response
from django.utils import timezone
from .models import Book
from .serializers import BookSerializer


class BookListCreateView(generics.ListCreateAPIView):
    queryset = Book.objects.all().order_by("serial_number")
    serializer_class = BookSerializer


class BookDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def patch(self, request, *args, **kwargs):
        book = self.get_object()
        data = request.data

        if "is_borrowed" in data:
            is_borrowed = data.get("is_borrowed")

            if is_borrowed:
                borrower = data.get("borrowed_by")
                if not borrower or len(borrower) != 6:
                    return Response(
                        {"error": "Add a valid 6-digit borrower ID."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                if book.is_borrowed:
                    return Response(
                        {"error": "This book is already borrowed."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                book.is_borrowed = True
                book.borrowed_by = borrower
                book.borrowed_at = timezone.now()
            else:
                if not book.is_borrowed:
                    return Response(
                        {"error": "This book is not borrowed."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                book.is_borrowed = False
                book.borrowed_by = None
                book.borrowed_at = None

            book.save()
            return Response(BookSerializer(book).data, status=status.HTTP_200_OK)

        return super().patch(request, *args, **kwargs)
