from django.urls import path
from myapp.views import *

urlpatterns=[
    
    path('',index,name='index'),
    path('register',register,name='register'),
    path('login',login_user,name='login'),
    path('logout',logout_user,name='logout'),
    path('shop',shop,name='shop'),
    path('shop-detail/<pid>',Product_detail,name='shop-detail'),
    path('checkout',checkout,name='checkout'),
    path('cart',cart,name='cart'),
    path('testimonial',testimonial,name='testimonial'),
    path('404',error_404,name='404'),
    path('contact',contact,name='contact'),

    path('getcategories',getcategories,name='getcategories'),
    path('getproducts',getproducts,name='getproducts'),
    path('search',search_product,name='search'),
    path('addtocart',addtocart,name='addtocart'),
    path('changeqty',changeqty,name='changeqty'),
    path('deletecart',deletecart,name='deletecart'),
    
    # path('save_response',save_response,name='save_response')
    path('makeorder',make_order,name='makeorder'),
    path('account',account,name='account'),

    path('address',address,name='address'),
    path('payment',payment,name='payment'),
    path('paymentfunc',payment_function,name='paymentfunc'),

    path('delete_all_order',delete_all_order,name='delete_all_order'),
    path('forget_password',forget_password,name='forget_password'),
    path('setnewpass',setnewpass,name='setnewpass'),
    path('edit_bill',edit_bill,name='edit_bill'),

    path('get_address',get_address,name='get_address'),

    path('related_product/',related_product,name='related_product')

    
]