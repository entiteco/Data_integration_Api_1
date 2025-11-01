from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
   name = models.CharField(max_length=100)  
   price = models.DecimalField(max_digits=10, decimal_places=2)
   description = models.TextField(blank=True, null=True)  
   created_at = models.DateTimeField(auto_now_add=True)  
   updated_at = models.DateTimeField(auto_now=True)  

def __str__(self):  
    return self.name 

class UserPermission(models.Model):
    """
    Custom model to link a User to a specific permission.
    """
    
    # Define the rights that can be assigned
    PERMISSION_CHOICES = [
        ('view_products', 'Can view product list and details'),
        ('add_products', 'Can add new products'),
        ('edit_products', 'Can update or delete products'),
        ('view_expensive_product', 'Can view the most expensive product'),
    ]

    # Link to the built-in User model. If a User is deleted,
    # all their permissions are also deleted.
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # The specific right, chosen from the list above
    permission = models.CharField(max_length=50, choices=PERMISSION_CHOICES)

    class Meta:
        # Ensures a user cannot have the same permission twice
        unique_together = ('user', 'permission')

    def __str__(self):
        # Provides a readable name in the Django admin
        return f"{self.user.username} - {self.get_permission_display()}"