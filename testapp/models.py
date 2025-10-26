from django.db import models
from django.contrib.auth.models import User

class Calculation(models.Model):
    operand1 = models.FloatField()
    operand2 = models.FloatField()
    operator = models.CharField(max_length=1, choices=[('+', '+'), ('-', '-'), ('*', '*'), ('/', '/')])
    result = models.FloatField(null=True, blank=True)
    error = models.CharField(max_length=255, null=True, blank=True)
    expression = models.CharField(max_length=255, default='')

    def __str__(self):
        return f"{self.operand1} {self.operator} {self.operand2} = {self.result if self.result is not None else self.error}"

    def save(self, *args, **kwargs):
        try:
            if self.operator == '+':
                self.result = self.operand1 + self.operand2
            elif self.operator == '-':
                self.result = self.operand1 - self.operand2
            elif self.operator == '*':
                self.result = self.operand1 * self.operand2
            elif self.operator == '/':
                if self.operand2 == 0:
                    self.error = "Error: Divide by Zero"
                    self.result = None
                else:
                    self.result = self.operand1 / self.operand2
            else:
                self.error = "Invalid operator"
                self.result = None

            if self.result is not None and abs(self.result) > 1e12: # 12 digits max, handling for overflow
                self.error = "Overflow"
                self.result = None

        except Exception as e:
            self.error = str(e)
            self.result = None
        
        self.expression = f"{self.operand1}{self.operator}{self.operand2}"

        super().save(*args, **kwargs)