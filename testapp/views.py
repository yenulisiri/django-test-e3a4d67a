from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework import permissions

class CalculationAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, pk=None):
        if pk:
            try:
                calculation = Calculation.objects.get(pk=pk)
                serializer = CalculationSerializer(calculation)
                return Response(serializer.data)
            except Calculation.DoesNotExist:
                return Response(status=status.HTTP_404_NOT_FOUND)
        
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            calculation = Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CalculationSerializer(calculation, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            calculation = Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)