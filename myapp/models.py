
from itertools import product
from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class RegisterInfo(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    register_time=models.DateTimeField(auto_now_add=True)


class LoginInfo(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    login_time=models.DateTimeField(auto_now_add=True)


class Category(models.Model):
    name=models.CharField(max_length=20)
    image=models.ImageField(upload_to='cat_img',null=True)

    def __str__(self):
        return self.name
    
class Products(models.Model):
    category=models.ForeignKey(Category,on_delete=models.CASCADE)
    name=models.CharField(max_length=20)
    price=models.IntegerField()
    image=models.ImageField(upload_to='pro_img')
    qty=models.FloatField(null=True)

    def __str__(self):
        return self.name
    

class AddtoCart(models.Model):
    product=models.ForeignKey(Products,on_delete=models.CASCADE)
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    Qty=models.IntegerField()

    def total_price(self):
        return self.Qty*self.product.price


class Address(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    first_name=models.CharField(max_length=20)
    last_name=models.CharField(max_length=20)
    company_name=models.CharField(max_length=20,blank=True,null=True)
    address=models.CharField(max_length=60)
    town=models.CharField(max_length=20)
    state=models.CharField(max_length=20)
    country=models.CharField(max_length=20)
    postcode=models.CharField()
    mobile=models.CharField(max_length=10)
    email=models.CharField(max_length=20)
    order_note=models.TextField()


class Order(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    order_id=models.CharField(max_length=100)
    pay_id=models.CharField(max_length=100)
    receipt_no=models.TextField()
    amount=models.IntegerField()
    status=models.CharField(max_length=20,default="PENDING")
    paytype=models.CharField(max_length=20,default="ONLINE")
    time=models.DateTimeField(auto_now_add=True)
    address=models.ForeignKey(Address,on_delete=models.CASCADE,null=True)

    def __str__(self):
        return self.order_id
    

class OrderDetail(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='details')
    product=models.ForeignKey(Products,on_delete=models.CASCADE)
    qty=models.IntegerField()
    price=models.FloatField()

    def total(self):
        return self.price*self.qty
    
  



    



